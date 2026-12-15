"""linux-r26 (camera run 25): RAM_PD 0x04281058/5C cleared (reads 0 after) but the DWC3 RAM stays dead.
r26: PLL 0x04264020 to the EG value (pll_fix=1, at 30 s, before USB) together with RAM_PD clear, then
cumulative DWC3-side steps with a RAM test after each: GCTL.DSBLCLKGTNG, GCTL.CORESOFTRESET pulse,
DCTL.CSFTRST, GCTL.RAMCLKSEL 1/2, USB reset cycle. At 190 s: probe the TG SRAM 0x04294000 (RAM_PD bit 30
domain, hung under SAPP before) to see whether RAM_PD works at all."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_usb_r26' not in s:
    s = sub(s, 'static int pll_fix;', 'static int pll_fix = 1;')
    helper = '''/* linux-r26: DWC3-side steps after PLL + RAM_PD, RAM test after each */
static void z50_usb_r26(void __iomem *core, void __iomem *rst)
{
	u32 v, sel;
	int i;

	if (z50_usb_ramtest(core, "r26 baseline (PLL EG + RAM_PD clear)"))
		return;
	v = readl(core + 0x110);
	writel(v | 1, core + 0x110);
	mdelay(2);
	pr_notice("z50: usb: r26 GCTL %#x -> %#x (DSBLCLKGTNG)@NL@", v, readl(core + 0x110));
	if (z50_usb_ramtest(core, "GCTL.DSBLCLKGTNG=1"))
		return;
	writel(readl(core + 0x110) | BIT(11), core + 0x110);
	mdelay(5);
	writel(readl(core + 0x110) & ~BIT(11), core + 0x110);
	mdelay(5);
	if (z50_usb_ramtest(core, "GCTL.CORESOFTRESET pulse"))
		return;
	writel(readl(core + 0x704) | BIT(30), core + 0x704);
	for (i = 0; i < 1000 && (readl(core + 0x704) & BIT(30)); i++)
		udelay(100);
	pr_notice("z50: usb: r26 DCTL.CSFTRST %s after %d x 100 us, DCTL %#x GCTL %#x@NL@",
		  readl(core + 0x704) & BIT(30) ? "STUCK" : "cleared", i, readl(core + 0x704), readl(core + 0x110));
	if (z50_usb_ramtest(core, "DCTL.CSFTRST"))
		return;
	for (sel = 1; sel <= 2; sel++) {
		writel((readl(core + 0x110) & ~0xc0u) | sel << 6, core + 0x110);
		mdelay(2);
		if (z50_usb_ramtest(core, sel == 1 ? "GCTL.RAMCLKSEL=1 (pipe)" : "GCTL.RAMCLKSEL=2 (pipe/2)"))
			return;
	}
	writel(readl(core + 0x110) & ~0xc0u, core + 0x110);
	writel(0x100, rst);
	mdelay(2);
	writel(0, rst);
	mdelay(2);
	writel(0x101, rst);
	mdelay(5);
	if (z50_usb_ramtest(core, "0x2b100000 reset cycle 0x100/0/0x101"))
		return;
	pr_notice("z50: usb: r26: no DWC3-side step brought the RAM up; GCTL %#x DCTL %#x@NL@",
		  readl(core + 0x110), readl(core + 0x704));
}

/* linux-r26: is the RAM_PD bit 30 (TG) domain readable now? It hung the bus under SAPP before r25. */
static int z50_tg_probe(void *unused)
{
	void __iomem *p;
	bool ok;
	u32 v;

	msleep(190000);
	pr_notice("z50: tgprobe: next: read 0x04294000 (TG SRAM, RAM_PD bit 30); if the log stops here it hung@NL@");
	msleep(1500);
	p = ioremap(0x04294000, 0x10);
	if (!p)
		return 0;
	v = z50_probe_readl(p, &ok);
	pr_notice("z50: tgprobe: 0x04294000 %s %#x@NL@", ok ? "reads" : "ABORT", v);
	if (ok) {
		writel(0x5a5aa5a5, p + 4);
		pr_notice("z50: tgprobe: 0x04294004 after writing 0x5a5aa5a5: %#x (%s)@NL@", readl(p + 4),
			  readl(p + 4) == 0x5a5aa5a5 ? "SRAM ALIVE: RAM_PD works" : "no");
	}
	iounmap(p);
	return 0;
}

static int __init z50_tg_probe_start(void)
{
	if (z50_on_camera())
		kthread_run(z50_tg_probe, NULL, "z50tg");
	return 0;
}
late_initcall(z50_tg_probe_start);

static int z50_usb_bringup(void *data)
{'''.replace('@NL@', chr(92) + 'n')
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', helper)
    s = sub(s, '\tz50_usb_ramtest(core, "r25 RAM_PD clear + reset release");\n',
            '\tz50_usb_r26(core, rst);\n')
    put(st, s)
print('z50-stages.c ok')
bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r25' if", "'kit': 'linux-r26' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r25'", "'out' / 'linux-r26'").replace('(out/linux-r25)', '(out/linux-r26)'))
print('kit ok')
