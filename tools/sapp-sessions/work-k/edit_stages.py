p = r'%USERPROFILE%\AppData\Local\Temp\claude\88b31bbebdeb2369\8f7ba43e-ccce-40ee-af40-24d125673a68\scratchpad\k\z50-stages.c'
s = open(p, encoding='utf-8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


sub(''' * Both are off unless the arguments are present, so the same image runs on QEMU virt.
 * Registers are mapped through permanent fixmap slots, which paging_init keeps
 * (early_fixmap_shutdown), so everything works from parse_early_param() onwards.
 * Put z50log= before z50led= on the command line: z50led= starts the console and mark 3.
 */''', ''' * Both are off unless the arguments are present, so the same image runs on QEMU virt.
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
 */''')
sub('#include <asm/fixmap.h>\n', '#include <asm/fixmap.h>\n#include <asm/z50-stage.h>\n')
sub('''static u32 klog_sector[128];
''', '''static u32 klog_sector[128];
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
''')
sub('''	size_t cap = (klog_count - 1) * KLOG_TEXT;''', '''	size_t cap = (klog_count - 2) * KLOG_TEXT;''')
sub('''	if (v[2] < 2 || v[2] > KLOG_MAX || (v[1] != 1 && v[1] != 0x200))
		return 0;''', '''	if (sd || v[2] < 3 || v[2] > KLOG_MAX || (v[1] != 1 && v[1] != 0x200))
		return 0;''')
sub('''	set_fixmap_io(FIX_EARLYCON_MEM_BASE, pa & PAGE_MASK);
	z50_led = (void __iomem *)(fix_to_virt(FIX_EARLYCON_MEM_BASE) + (pa & ~PAGE_MASK));
	if (klog_count) {''', '''	set_fixmap_io(FIX_EARLYCON_MEM_BASE, pa & PAGE_MASK);
	z50_led = (void __iomem *)(fix_to_virt(FIX_EARLYCON_MEM_BASE) + (pa & ~PAGE_MASK));
	if (sd) {
		pr_notice("z50: card console already running (SAPP mailbox)\\n");
	} else if (klog_count) {''')
sub('''early_param("z50led", z50_led_param);''', '''early_param("z50led", z50_led_param);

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
	pr_notice("z50: early card console from the SAPP mailbox arg0=%#x step=%#x sectors=%u boot=%#x\\n",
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
		pr_notice("z50: card console moved to fixmap\\n");
	}
	z50_identity = false;
}''')
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
