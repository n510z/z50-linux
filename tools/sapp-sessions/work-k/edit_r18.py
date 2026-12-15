"""linux-r18 (camera run 17): GEVNTADR does not take writes at all (test write 0xa0001000 reads 0),
while DCFG/DEVTEN/DCTL do: the DWC3 bus-clock domain (event buffer, DMA) is not clocked.
The clock block 0x04264000 (+0x20 PLL config, mirrored every 0x80) is set by the loader reset code
(0x1276c: +0 = 0x21, +0x20 = 0x15080803) and re-set by EG's reset code as its very first store
(0x1002bd9c: +0 = 0x21, +0x20 = 0x153b0803). On the SAPP path EG never runs, so the PLL stays at the
loader value (field 0x08 instead of 0x3b) - kernel decompression takes 7.8 s, the CPU looks slow too.
r18 sets the EG value 30 s after boot (pll_fix param, default 1), with a CPU speed loop before and
after and a card-log flush around the step. USB (35 s) then shows whether GEVNTADR takes writes."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
NL = '\\n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_pll_fix' not in s:
    s = s.rstrip('\n') + '\n' + r'''
/*
 * linux-r18: main PLL 0x04264020 to the EG value (see the r18 edit script). EG changes it with two
 * plain stores at its reset entry, so the clock block switches glitch-free.
 */
static int pll_fix = 1;
module_param(pll_fix, int, 0644);

static u64 z50_speed_loop(void)
{
	u64 t0 = ktime_get_ns();
	volatile u32 n;

	for (n = 0; n < 4000000; n++)
		;
	return ktime_get_ns() - t0;
}

static int z50_pll_fix(void *unused)
{
	void __iomem *clk;
	unsigned long flags;
	u32 v0, v20, a20;
	u64 t0, t1;

	msleep(30000);
	clk = ioremap(0x04264000, 0x100);
	if (!clk)
		return -ENOMEM;
	v0 = readl(clk);
	v20 = readl(clk + 0x20);
	t0 = z50_speed_loop();
	pr_notice("z50: pll: 0x04264000 = %#x, +0x20 = %#x, +0x24 %#x +0x40 %#x; 4M-loop %llu us; pll_fix %dNL",
		  v0, v20, readl(clk + 0x24), readl(clk + 0x40), t0 / 1000, pll_fix);
	if (!pll_fix || v20 == 0x153b0803)
		return 0;
	pr_notice("z50: pll: next: +0x20 = 0x153b0803 (EG); if the log stops here, the PLL change hung the SoCNL");
	msleep(1500);
	local_irq_save(flags);
	writel(0x21, clk);
	writel(0x153b0803, clk + 0x20);
	dsb(sy);
	local_irq_restore(flags);
	msleep(100);
	a20 = readl(clk + 0x20);
	t1 = z50_speed_loop();
	pr_notice("z50: pll: done: +0x20 reads %#x; 4M-loop %llu us (was %llu us)NL", a20, t1 / 1000, t0 / 1000);
	return 0;
}

static int __init z50_pll_start(void)
{
	if (z50_on_camera())
		kthread_run(z50_pll_fix, NULL, "z50pll");
	return 0;
}
late_initcall(z50_pll_start);
'''.replace('NL"', NL + '"')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r17' if", "'kit': 'linux-r18' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r17'", "'out' / 'linux-r18'").replace('(out/linux-r17)', '(out/linux-r18)'))
print('kit ok')
