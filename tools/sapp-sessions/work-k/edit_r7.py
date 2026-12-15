"""linux-r7: SD (sdhci-milbeaut) with a card-log hand-over from PIO to the block layer, and
fault-tolerant USB probing (external aborts are caught instead of killing init)."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:80]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')

for inc in ('#include <linux/bio.h>\n', '#include <linux/blkdev.h>\n', '#include <linux/kthread.h>\n',
            '#include <linux/clk-provider.h>\n', '#include <linux/clkdev.h>\n', '#include <linux/major.h>\n',
            '#include <linux/bug.h>\n'):
    if inc not in s:
        s = s.replace('#include <linux/delay.h>\n', '#include <linux/delay.h>\n' + inc, 1)

# 1. klog_put: PIO until the hand-over, then a RAM shadow that a kthread writes through mmcblk0
s = sub(s, '''	memcpy(&klog_sector[124], klog_nonce, sizeof(klog_nonce));
	if (sd_write_sector(klog_arg0 + index * klog_step, klog_sector))
		klog_errors++;
}
''', '''	memcpy(&klog_sector[124], klog_nonce, sizeof(klog_nonce));
	if (klog_pio_off) {
		memcpy(klog_shadow[index], klog_sector, 512);
		set_bit(index, klog_dirty);
		return;
	}
	if (sd_write_sector(klog_arg0 + index * klog_step, klog_sector))
		klog_errors++;
}
''')
s = sub(s, 'static bool z50_identity = true;', '''/* linux-r7: after the hand-over to sdhci-milbeaut, sectors go to this shadow and z50_klog_flusher */
static bool klog_pio_off;
static u32 klog_shadow[KLOG_MAX][128];
static DECLARE_BITMAP(klog_dirty, KLOG_MAX);
static bool z50_identity = true;''')

SD = r'''
/*
 * linux-r7: SD card driver. Stock firmware (FUN_1026adfe): the card host at 0x2A100000 is the
 * Milbeaut F_SDH30 bridge (+0x200 soft reset, +0x210 WP/CD, +0x230 CDR) on INTID 230, i.e. the
 * mainline sdhci-milbeaut driver. Its "core" clock rate sets the bridge's base clock (CR_SET
 * BCLKFREQ = rate / 4 MHz), so the rate is taken from what the boot ROM programmed.
 *
 * The PIO card console and the driver must never drive the host together. The whole boot and the
 * selftest are logged by PIO first; 20 s after late init the console switches to a RAM shadow,
 * the "nikon,z50-sd-handover" child (sdhci) is created, and a kthread writes the dirty KERNLOG
 * sectors through mmcblk0 (same LBAs, nothing else on the card is written).
 */
static struct block_device *klog_bdev;

static int z50_klog_write_bdev(u32 index, struct page *page)
{
	u64 at = (u64)klog_arg0 + (u64)index * klog_step;
	sector_t sector = klog_step == 1 ? at : at >> 9;	/* SDHC block address or SDSC byte address */
	struct bio *bio = bio_alloc(klog_bdev, 1, REQ_OP_WRITE | REQ_SYNC | REQ_FUA, GFP_KERNEL);
	int err;

	bio->bi_iter.bi_sector = sector;
	__bio_add_page(bio, page, 512, 0);
	err = submit_bio_wait(bio);
	bio_put(bio);
	return err;
}

static int z50_klog_flusher(void *unused)
{
	struct page *page = alloc_page(GFP_KERNEL);
	unsigned long flags;
	int tries, written = 0, failed = 0;
	u32 i;

	if (!page)
		return -ENOMEM;
	for (tries = 0; tries < 120 && !klog_bdev; tries++) {
		struct block_device *b = blkdev_get_by_dev(MKDEV(MMC_BLOCK_MAJOR, 0), FMODE_WRITE, NULL);

		if (!IS_ERR(b))
			klog_bdev = b;
		else
			msleep(500);
	}
	if (!klog_bdev) {
		pr_notice("z50: card log: mmcblk0 never appeared, the log after the hand-over stays in RAM\n");
		return -ENODEV;
	}
	pr_notice("z50: card log: mmcblk0 open, KERNLOG sectors now written through the block layer\n");
	for (;;) {
		for (i = 0; i < klog_count; i++) {
			if (!test_and_clear_bit(i, klog_dirty))
				continue;
			raw_spin_lock_irqsave(&klog_lock, flags);
			memcpy(page_address(page), klog_shadow[i], 512);
			raw_spin_unlock_irqrestore(&klog_lock, flags);
			if (z50_klog_write_bdev(i, page)) {
				klog_errors++;
				if (failed++ < 3)
					pr_notice("z50: card log: block write of sector %u failed\n", i);
			} else if (!written++) {
				pr_notice("z50: card log: first block-layer write done (sector %u)\n", i);
			}
		}
		msleep(300);
	}
	return 0;
}

static void z50_sd_clocks(void)	/* runs from the hand-over kthread, after init memory is freed */
{
	struct clk_hw *hw;
	u32 cr, caps, rate;

	writel(7, gate);		/* stays open from here on: the driver owns the host */
	dsb(sy);
	cr = readl(sd + 0x220);
	caps = readl(sd + 0x40);
	rate = ((cr >> 8) & 0x3f) * 4000000;
	if (!rate)
		rate = ((caps >> 8) & 0xff) * 1000000;
	if (!rate)
		rate = 50000000;
	pr_notice("z50: sd: CR_SET %#x CAPS %#x CDR %#x WP_CD %#x -> core clock %u Hz\n",
		  cr, caps, readl(sd + 0x230), readl(sd + 0x210), rate);
	hw = clk_hw_register_fixed_rate(NULL, "z50-sd-core", NULL, 0, rate);
	if (!IS_ERR(hw))
		clk_hw_register_clkdev(hw, "core", "2a100000.mmc");
	hw = clk_hw_register_fixed_rate(NULL, "z50-sd-iface", NULL, 0, 100000000);
	if (!IS_ERR(hw))
		clk_hw_register_clkdev(hw, "iface", "2a100000.mmc");
}

static int z50_sd_handover(void *np)
{
	unsigned long flags;

	msleep(20000);
	pr_notice("z50: sd: hand-over: PIO card console stops, sdhci-milbeaut takes the host\n");
	z50_log_flush();
	raw_spin_lock_irqsave(&klog_lock, flags);
	klog_pio_off = true;
	raw_spin_unlock_irqrestore(&klog_lock, flags);
	z50_sd_clocks();
	kthread_run(z50_klog_flusher, NULL, "z50klog");
	pr_notice("z50: sd: creating the sdhci-milbeaut device: %d\n", of_platform_populate(np, NULL, NULL, NULL));
	return 0;
}

static int __init z50_sd_start(void)
{
	struct device_node *np = of_find_compatible_node(NULL, NULL, "nikon,z50-sd-handover");

	if (!np || !sd || !z50_on_camera())
		return 0;
	kthread_run(z50_sd_handover, np, "z50sd");
	return 0;
}
late_initcall(z50_sd_start);
'''
if 'z50_sd_start' not in s:
    s = s.rstrip('\n') + '\n' + SD

# 2. fault-tolerant MMIO probe for the USB block
PROBE = r'''
/*
 * linux-r7: camera run 6 - the first read of the USB glue 0x2AA20000 raised a synchronous external
 * abort (FSR 0x008) and killed init. Probe reads go through z50_probe_readl: the abort is caught,
 * the load is skipped and the read returns 0xffffffff with *ok = false.
 */
static int z50_probe_active, z50_probe_faulted;

static int z50_abort_hook(unsigned long addr, unsigned int fsr, struct pt_regs *regs)
{
	if (!READ_ONCE(z50_probe_active))
		return 1;		/* not ours: the normal "Unhandled fault" path */
	z50_probe_faulted = 1;
	regs->ARM_pc += 4;
	return 0;
}

static u32 z50_probe_readl(void __iomem *p, bool *ok)
{
	u32 v = 0xffffffff;

	preempt_disable();
	z50_probe_faulted = 0;
	WRITE_ONCE(z50_probe_active, 1);
	barrier();
	asm volatile("ldr %0, [%1]\n\tdsb sy" : "+r" (v) : "r" (p) : "memory");
	barrier();
	WRITE_ONCE(z50_probe_active, 0);
	*ok = !z50_probe_faulted;
	preempt_enable();
	return v;
}
'''
if 'z50_probe_readl' not in s:
    s = sub(s, '/*\n * linux-r6: USB.', PROBE.lstrip('\n') + '\n/*\n * linux-r6: USB.')
    s = sub(s, '\t\tregister_undef_hook(&z50_nsacr_hook);\n',
            '\t\tregister_undef_hook(&z50_nsacr_hook);\n'
            '\t\thook_fault_code(8, z50_abort_hook, SIGBUS, 0, "z50 probe external abort");\n')

old_usb_head = '''	pr_notice("z50: usb: reading glue 0x2aa20000\\n");
	v = readl(glue);
'''
new_usb_head = '''	{
		static const u32 pa[] = { 0x2aa20000, 0x2aa20008, 0x2aa20800, 0x2aa0c120, 0x2aa31080, 0x2b100000 };
		void __iomem *va[] = { glue, glue + 8, glue + 0x800, core + 0x120, phy, rst };
		bool ok, any = false;
		int i;

		for (i = 0; i < ARRAY_SIZE(pa); i++) {
			v = z50_probe_readl(va[i], &ok);
			pr_notice("z50: usb: probe %#x: %s %#x\\n", pa[i], ok ? "read" : "EXTERNAL ABORT", v);
			any |= !ok;
		}
		if (any) {
			pr_notice("z50: usb: the USB block is not clocked on the SAPP path, USB skipped\\n");
			return 0;
		}
	}
	pr_notice("z50: usb: reading glue 0x2aa20000\\n");
	v = readl(glue);
'''
if 'z50: usb: probe' not in s:
    s = sub(s, old_usb_head, new_usb_head)
put(st, s)
print('z50-stages.c ok')

rp = L / 'release.py'
r = rp.read_text(encoding='utf-8')
anchor = '        dts = dts.replace("loglevel=7", "console=ttyGS0,115200 loglevel=7", 1)\n'
add = anchor + ('        root += (\'z50-sd { compatible = "nikon,z50-sd-handover"; #address-cells = <1>; #size-cells = <1>; ranges; \'\n'
                '                 \'mmc@2a100000 { compatible = "socionext,milbeaut-m10v-sdhci-3.0"; reg = <0x2a100000 0x1000>; \'\n'
                '                 \'interrupts = <0 198 4>; bus-width = <4>; non-removable; no-1-8-v; cap-sd-highspeed; \'\n'
                '                 \'max-frequency = <25000000>; disable-wp; no-sdio; no-mmc; }; };\')\n')
if 'nikon,z50-sd-handover' not in r:
    r = sub(r, anchor, add)
    put(rp, r)
print('release ok')

cfg = L / 'kernel/z50-sapp.config'
c = cfg.read_text(encoding='utf-8')
if 'CONFIG_COMMON_CLK=y' not in c:
    put(cfg, c.rstrip('\n') + '\n# linux-r7: fixed clocks for sdhci-milbeaut, registered from z50-stages.c\nCONFIG_COMMON_CLK=y\n')
print('config ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r6' if", "'kit': 'linux-r7' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r6'", "'out' / 'linux-r7'").replace('(out/linux-r6)', '(out/linux-r7)'))
print('kit ok')
