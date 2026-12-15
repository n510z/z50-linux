// SPDX-License-Identifier: GPL-2.0
/*
 * Nikon Z50 bring-up: boot stage marks on the card LED and a kernel console on the SD card.
 *
 * The camera has no reachable UART. Two channels exist before a real SD driver:
 *
 * LED: GPIO port register 0x04282020, bit 9, write mask in bit 25 (the card LED that the
 * DSC BootLoader and all SAPP stages use). "z50led=<phys>". A mark N = N short LED-off
 * pulses and a long LED-on pause; the LED stays on afterwards. On panic it blinks evenly.
 *
 * Card console: "z50log=<arg0>,<step>,<count>" (hex), written into the DTB by the SAPP loader
 * after it proved that KERNLOG.BIN is <count> consecutive card sectors: sector i is the SD
 * command argument arg0 + i*step (step 1 = SDHC block addressing, 0x200 = SDSC bytes).
 * The SDHCI host at 0x2a100000 is still set up by the boot ROM; sectors are written by PIO
 * CMD24 exactly like the loader's BOOTLOG.BIN journal (mv10/apps/fwpatch/sapp_pio_log.py),
 * with the host gate [0x28000000]=7 held only during the write, as the loader does after its
 * 0x854 step. A console is registered with CON_PRINTBUFFER, so the whole log from the first
 * line is replayed and then every printk line (and /dev/kmsg write) reaches the card before
 * printk returns: the card log ends where the kernel stopped.
 *
 * KERNLOG.BIN layout: sector 0 = status header (written at stage marks), sectors 1..count-1 =
 * a ring of console text, 480 bytes per sector. Every sector keeps a 32-byte trailer at +480:
 * magic "KLOG", index, sequence (increases with every sector write), boot id, nonce. The newest
 * sector has the highest sequence; the reader starts after it when the ring has wrapped and
 * ignores sectors with another boot id (left from an earlier run).
 *
 * Both are off unless the arguments are present, so the same image runs on QEMU virt.
 * Registers are mapped through permanent fixmap slots, which paging_init keeps
 * (early_fixmap_shutdown), so everything works from parse_early_param() onwards.
 * Put z50log= before z50led= on the command line: z50led= starts the console and mark 3.
 *
 * linux-r2: the SAPP loader leaves a boot-mark service and a mailbox in DDR (sapp/z50_service.py,
 * asm/z50-stage.h). Then the card console starts at the top of setup_arch() already, from the
 * mailbox, through the 1:1 sections head.S adds for the SD host, gate and LED, and moves to the
 * fixmap right after early_ioremap_init(), before paging_init drops the 1:1 sections.
 * z50_early_mark() records C marks into the service's record sector (the last KERNLOG sector);
 * the text ring is sectors 1..count-2.
 */
#include <linux/console.h>
#include <linux/init.h>
#include <linux/io.h>
#include <linux/kernel.h>
#include <linux/panic.h>
#include <linux/printk.h>
#include <linux/spinlock.h>
#include <linux/string.h>
#include <linux/z50-stage.h>
#include <linux/smp.h>
#include <linux/sizes.h>
#include <asm/fixmap.h>
#include <asm/smp_plat.h>
#include <asm/z50-stage.h>

#define Z50_LED_BIT	9
#define Z50_TICKS_MS	48000u
#define Z50_SD_PHYS	0x2a100000
#define Z50_GATE_PHYS	0x28000000
#define KLOG_TEXT	480
#define KLOG_MAX	512
#define KLOG_MAGIC	0x474f4c4b	/* "KLOG" */

static void __iomem *z50_led;
static void __iomem *sd;
static void __iomem *gate;
static u32 klog_arg0, klog_step, klog_count;
static u32 klog_seq, klog_errors, klog_stage, klog_wraps, klog_boot;
static size_t klog_pos;			/* bytes written into the ring */
static DEFINE_RAW_SPINLOCK(klog_lock);
static const u32 klog_nonce[4] = { 0x5a3c9e21, 0x0b7d4f66, 0xd2e81a93, 0x6c45b0f7 };
static char klog_ring[(KLOG_MAX - 1) * KLOG_TEXT];
static u32 klog_sector[128];
static bool z50_identity = true;	/* 1:1 sections from head.S, until z50_early_fixmap() */

static bool z50_on_camera(void)
{
	u32 cbar;

	asm volatile("mrc p15, 4, %0, c15, c0, 0" : "=r" (cbar));
	return cbar == 0x04300000;
}

/* the loader's mailbox through the 1:1 section, or NULL */
static u32 *z50_mailbox(void)
{
	u32 *mb = (u32 *)Z50_MB_PHYS;

	if (!z50_identity || !z50_on_camera() || READ_ONCE(mb[0]) != Z50_MB_MAGIC)
		return NULL;
	return mb;
}

void z50_early_mark(unsigned int id, unsigned long value)
{
	if (z50_mailbox())
		((void (*)(u32, u32))Z50_SVC_C)(id, value);
}

static u64 z50_counter(void)
{
	u64 v;

	asm volatile("isb\n\tmrrc p15, 0, %Q0, %R0, c14" : "=r" (v));
	return v;
}

static void z50_wait_ms(unsigned int ms)
{
	u64 start = z50_counter();
	u64 ticks = (u64)ms * Z50_TICKS_MS;
	unsigned long spins = 0;

	while (z50_counter() - start < ticks && ++spins < 20000000UL)
		cpu_relax();
}

static void z50_led_set(bool on)
{
	writel_relaxed((1u << (Z50_LED_BIT + 16)) | (on ? 1u << Z50_LED_BIT : 0), z50_led);
	dsb(st);
}

/* --- SDHCI PIO, a C transcription of the loader's camera-proven pio_write --- */

static int sd_poll(u32 bit)
{
	unsigned long n;

	for (n = 0x200000; n; n--) {
		u32 s = readl(sd + 0x30);

		if (s & 0xffff8000)
			return -EIO;
		if (s & bit)
			return 0;
	}
	return -ETIMEDOUT;
}

static int sd_idle(void)
{
	unsigned long n;

	for (n = 0x200000; n; n--)
		if (!(readl(sd + 0x24) & 3))
			return 0;
	return -ETIMEDOUT;
}

static void sd_reset(void)
{
	unsigned long n;

	writel(readl(sd + 0x2c) | 0x06000000, sd + 0x2c);
	for (n = 0x200000; n && (readl(sd + 0x2c) & 0x06000000); n--)
		;
	writel(~0u, sd + 0x30);
}

static int sd_write_sector(u32 arg, const u32 *buf)
{
	u32 sig, en, g;
	int i, err;

	/*
	 * Open the host gate before touching any SD host register: with the gate closed (as the
	 * loader leaves it after 0x854) a host register read never completes (camera run 2,
	 * 2026-11-21: the kernel stopped in its first card write right after mark 0x32).
	 */
	g = readl(gate);
	writel(7, gate);
	dsb(sy);
	sig = readl(sd + 0x38);
	en = readl(sd + 0x34);
	writel(0, sd + 0x38);
	writel(~0u, sd + 0x34);
	writel(~0u, sd + 0x30);
	err = sd_idle();
	if (!err) {
		writel(0x00010200, sd + 0x04);
		writel(arg, sd + 0x08);
		writel(0x183a0000, sd + 0x0c);		/* CMD24, R1, data */
		err = sd_poll(1);
		if (!err && (readl(sd + 0x10) & 0xfdffe008))
			err = -EIO;
		if (!err)
			err = sd_poll(0x10);
		if (!err) {
			writel(0x10, sd + 0x30);
			for (i = 0; i < 128; i++)
				writel(buf[i], sd + 0x20);
			err = sd_poll(2);
		}
		if (!err)
			err = sd_idle();
	}
	if (err)
		sd_reset();
	writel(~0u, sd + 0x30);
	writel(en, sd + 0x34);
	writel(sig, sd + 0x38);
	writel(g, gate);
	return err;
}

/* klog_sector[0..119] already hold the text; add the trailer and write sector @index */
static void klog_put(u32 index)
{
	klog_sector[120] = KLOG_MAGIC;
	klog_sector[121] = index;
	klog_sector[122] = ++klog_seq;
	klog_sector[123] = klog_boot;
	memcpy(&klog_sector[124], klog_nonce, sizeof(klog_nonce));
	if (sd_write_sector(klog_arg0 + index * klog_step, klog_sector))
		klog_errors++;
}

static void klog_put_ring(u32 slot)
{
	memcpy(klog_sector, klog_ring + slot * KLOG_TEXT, KLOG_TEXT);
	klog_put(slot + 1);
}

static void klog_header(void)
{
	memset(klog_sector, 0, KLOG_TEXT);
	scnprintf((char *)klog_sector, KLOG_TEXT,
		  "Z50 KERNLOG v2\nstage=%#x pos=%zu wraps=%u errors=%u counter=%llu\n",
		  klog_stage, klog_pos, klog_wraps, klog_errors, z50_counter());
	klog_put(0);
}

static void z50_con_write(struct console *con, const char *s, unsigned int n)
{
	size_t cap = (klog_count - 2) * KLOG_TEXT;
	u32 first = U32_MAX, slot = 0;
	unsigned long flags;

	raw_spin_lock_irqsave(&klog_lock, flags);
	while (n--) {
		size_t at = klog_pos % cap;

		if (at % KLOG_TEXT == 0) {
			/* entering a slot: drop what the previous lap left there */
			if (first != U32_MAX)
				klog_put_ring(slot);
			slot = at / KLOG_TEXT;
			memset(klog_ring + at, 0, KLOG_TEXT);
			if (at == 0 && klog_pos)
				klog_wraps++;
			first = slot;
		} else if (first == U32_MAX) {
			slot = at / KLOG_TEXT;
			first = slot;
		}
		klog_ring[at] = *s++;
		klog_pos++;
	}
	if (first != U32_MAX)
		klog_put_ring(slot);
	raw_spin_unlock_irqrestore(&klog_lock, flags);
}

static struct console z50_card_console = {
	.name	= "z50card",
	.write	= z50_con_write,
	.flags	= CON_PRINTBUFFER | CON_ANYTIME,
	.index	= -1,
};

void z50_log_flush(void)
{
	unsigned long flags;

	if (!sd)
		return;
	raw_spin_lock_irqsave(&klog_lock, flags);
	klog_header();
	raw_spin_unlock_irqrestore(&klog_lock, flags);
}

void z50_boot_stage(unsigned int n)
{
	if (!z50_led)
		return;
	pr_notice("stage=z50.led-%u\n", n);
	klog_stage = n;
	z50_log_flush();
	while (n--) {
		z50_led_set(false);
		z50_wait_ms(200);
		z50_led_set(true);
		z50_wait_ms(300);
	}
	z50_wait_ms(1500);
}

void z50_led_final(bool on)
{
	if (z50_led)
		z50_led_set(on);
}

static long z50_panic_blink(int state)
{
	static bool noted;

	if (!noted && sd) {
		noted = true;
		klog_stage = 0x100;
		z50_log_flush();
	}
	z50_led_set(state);
	return 0;
}

static int __init z50_log_param(char *arg)
{
	u32 v[3];
	int i;

	for (i = 0; i < 3; i++) {
		char *next = arg ? strchr(arg, ',') : NULL;

		if (!arg)
			return -EINVAL;
		if (next)
			*next++ = 0;
		if (kstrtou32(arg, 16, &v[i]))
			return -EINVAL;
		arg = next;
	}
	if (sd || v[2] < 3 || v[2] > KLOG_MAX || (v[1] != 1 && v[1] != 0x200))
		return 0;
	klog_arg0 = v[0];
	klog_step = v[1];
	klog_count = v[2];
	return 0;
}
early_param("z50log", z50_log_param);

static int __init z50_led_param(char *arg)
{
	unsigned long pa;

	if (!arg || kstrtoul(arg, 0, &pa) || !pa || (pa & 3))
		return -EINVAL;
	set_fixmap_io(FIX_EARLYCON_MEM_BASE, pa & PAGE_MASK);
	z50_led = (void __iomem *)(fix_to_virt(FIX_EARLYCON_MEM_BASE) + (pa & ~PAGE_MASK));
	if (sd) {
		pr_notice("z50: card console already running (SAPP mailbox)\n");
	} else if (klog_count) {
		set_fixmap_io(FIX_Z50_SD, Z50_SD_PHYS);
		set_fixmap_io(FIX_Z50_GATE, Z50_GATE_PHYS);
		sd = (void __iomem *)fix_to_virt(FIX_Z50_SD);
		gate = (void __iomem *)fix_to_virt(FIX_Z50_GATE);
		klog_boot = (u32)(z50_counter() >> 4) | 1;
		klog_header();
		register_console(&z50_card_console);
		pr_notice("z50: card console arg0=%#x step=%#x sectors=%u\n", klog_arg0, klog_step, klog_count);
	}
	panic_blink = z50_panic_blink;
	z50_boot_stage(3);
	return 0;
}
early_param("z50led", z50_led_param);

/* top of setup_arch(): start the card console from the loader's mailbox, if there is one */
void __init z50_early_console(void)
{
	u32 *mb = z50_mailbox();

	if (!mb || sd || mb[4] < 3 || mb[4] > KLOG_MAX || (mb[3] != 1 && mb[3] != 0x200))
		return;
	klog_arg0 = mb[2];
	klog_step = mb[3];
	klog_count = mb[4];
	klog_boot = mb[8];
	z50_led = (void __iomem *)0x04282020;
	gate = (void __iomem *)Z50_GATE_PHYS;
	sd = (void __iomem *)Z50_SD_PHYS;
	klog_header();
	register_console(&z50_card_console);
	pr_notice("z50: early card console from the SAPP mailbox arg0=%#x step=%#x sectors=%u boot=%#x\n",
		  klog_arg0, klog_step, klog_count, klog_boot);
}

/* after early_ioremap_init(): leave the 1:1 sections before paging_init removes them */
void __init z50_early_fixmap(void)
{
	unsigned long flags;

	if (sd && z50_identity) {
		set_fixmap_io(FIX_EARLYCON_MEM_BASE, 0x04282000);
		set_fixmap_io(FIX_Z50_SD, Z50_SD_PHYS);
		set_fixmap_io(FIX_Z50_GATE, Z50_GATE_PHYS);
		raw_spin_lock_irqsave(&klog_lock, flags);
		z50_led = (void __iomem *)(fix_to_virt(FIX_EARLYCON_MEM_BASE) + 0x20);
		sd = (void __iomem *)fix_to_virt(FIX_Z50_SD);
		gate = (void __iomem *)fix_to_virt(FIX_Z50_GATE);
		z50_identity = false;
		raw_spin_unlock_irqrestore(&klog_lock, flags);
		pr_notice("z50: card console moved to fixmap\n");
	}
	z50_identity = false;
}

/*
 * linux-r4: second core through the boot ROM's park loop (HWBOOT 0x127ac, camera-dumped): core 1
 * waits in WFE until [0x04008ff8] == 0xbabebabe, clears it and jumps to [0x04008ff0] (ARM state,
 * MMU off). DT: cpus { enable-method = "nikon,z50-rom-park"; }.
 */
#define Z50_PARK_PHYS	0x04008000
#define Z50_PARK_ENTRY	0xff0
#define Z50_PARK_FLAG	0xff8
#define Z50_PARK_MAGIC	0xbabebabe

static int z50_boot_secondary(unsigned int cpu, struct task_struct *idle)
{
	void __iomem *park = ioremap(Z50_PARK_PHYS, SZ_4K);

	if (!park)
		return -ENOMEM;
	pr_notice("z50: releasing cpu%u (mpidr %#x) from the ROM park loop, entry %#lx\n",
		  cpu, cpu_logical_map(cpu), (unsigned long)__pa_symbol(secondary_startup));
	writel_relaxed(__pa_symbol(secondary_startup), park + Z50_PARK_ENTRY);
	dsb(sy);
	writel_relaxed(Z50_PARK_MAGIC, park + Z50_PARK_FLAG);
	dsb(sy);
	sev();
	iounmap(park);
	return 0;
}

static const struct smp_operations z50_smp_ops __initconst = {
	.smp_boot_secondary	= z50_boot_secondary,
};
CPU_METHOD_OF_DECLARE(z50_rom_park, "nikon,z50-rom-park", &z50_smp_ops);

/* what the CPU allows: VFP needs CPACR cp10/cp11, which Non-secure code only gets via NSACR */
static int __init z50_cpu_report(void)
{
	u32 nsacr, cpacr, pfr1, actlr, mpidr;

	if (!z50_on_camera())
		return 0;
	asm volatile("mrc p15, 0, %0, c1, c1, 2" : "=r" (nsacr));
	asm volatile("mrc p15, 0, %0, c1, c0, 2" : "=r" (cpacr));
	asm volatile("mrc p15, 0, %0, c0, c1, 1" : "=r" (pfr1));
	asm volatile("mrc p15, 0, %0, c1, c0, 1" : "=r" (actlr));
	asm volatile("mrc p15, 0, %0, c0, c0, 5" : "=r" (mpidr));
	pr_notice("z50: cpu regs NSACR=%#x CPACR=%#x ID_PFR1=%#x ACTLR=%#x MPIDR=%#x online=%u\n",
		  nsacr, cpacr, pfr1, actlr, mpidr, num_online_cpus());
	return 0;
}
late_initcall(z50_cpu_report);
