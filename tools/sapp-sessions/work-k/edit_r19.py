"""linux-r19 (camera run 18): the PLL 0x04264020 change to the EG value took (reads 0x153b0803, no hang)
but changed nothing: same CPU loop time, GEVNTADR still takes no write, no events. GEVNTSIZ next to it
does take writes (reads 0x1000 = Linux value), so this is not a dead clock domain for the whole block.
r19: a write/readback matrix over DWC3 RW registers before the controller is created (FIFO sizes,
thresholds, event buffer LO/HI/SIZ with several values and orders, under GCTL core soft reset,
endpoint command parameters), to see which registers ignore writes. pll_fix default now 0."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
NL = '\\n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_usb_regtest' not in s:
    FN = r'''/* linux-r19: which DWC3 registers take a write under SAPP (camera run 18: GEVNTADR none, GEVNTSIZ yes) */
static void z50_usb_wtest(void __iomem *core, u32 off, u32 val)
{
	u32 old = readl(core + off), got;

	writel(val, core + off);
	got = readl(core + off);
	writel(old, core + off);
	pr_notice("z50: usb: r19 wtest %#x: was %#x, wrote %#x, reads %#x, restored %#x%sNL",
		  0x2aa0c000 + off, old, val, got, readl(core + off), got == val ? " SAME" : "");
}

static void z50_usb_regtest(void __iomem *core)
{
	static const u32 t[][2] = {
		{ 0x108, 0x3f3f0000 }, { 0x10c, 0x3f3f0000 }, { 0x300, 0x00400042 }, { 0x304, 0x00400042 },
		{ 0x380, 0x00400042 }, { 0x400, 0xc95c8c00 }, { 0x400, 0xffffffff }, { 0x400, 0x400 },
		{ 0x400, 0x1 }, { 0x404, 0xffffffff }, { 0x404, 0x1 }, { 0x408, 0x80000400 }, { 0x408, 0x400 },
		{ 0x410, 0xa0002000 }, { 0x710, 0xffffffff }, { 0x800, 0xffffffff }, { 0x804, 0xffffffff },
		{ 0x808, 0xffffffff }, { 0x818, 0xffffffff },
	};
	u32 i, g, lo;

	pr_notice("z50: usb: r19 regtest: GCTL %#x DCTL %#x GSTS %#x GUCTL %#x GEVNT %#x:%#x %#x %#xNL",
		  readl(core + 0x110), readl(core + 0x704), readl(core + 0x118), readl(core + 0x12c),
		  readl(core + 0x404), readl(core + 0x400), readl(core + 0x408), readl(core + 0x40c));
	for (i = 0; i < ARRAY_SIZE(t); i++)
		z50_usb_wtest(core, t[i][0], t[i][1]);
	/* HI first, then LO; SIZ masked first, then LO */
	writel(0, core + 0x404);
	writel(0xa0001000, core + 0x400);
	lo = readl(core + 0x400);
	writel(0x80001000, core + 0x408);
	writel(0xa0001000, core + 0x400);
	pr_notice("z50: usb: r19 order: HI,LO -> %#x; SIZ masked,LO -> %#x (SIZ %#x)NL", lo, readl(core + 0x400),
		  readl(core + 0x408));
	writel(0, core + 0x408);
	/* under GCTL core soft reset */
	g = readl(core + 0x110);
	writel(g | BIT(11), core + 0x110);
	udelay(100);
	writel(0xa0001000, core + 0x400);
	lo = readl(core + 0x400);
	writel(g, core + 0x110);
	udelay(100);
	pr_notice("z50: usb: r19 under GCTL soft reset: LO -> %#x; after release LO %#x GCTL %#xNL", lo,
		  readl(core + 0x400), readl(core + 0x110));
	writel(0xa0001000, core + 0x400);
	pr_notice("z50: usb: r19 after release, write again: LO %#xNL", readl(core + 0x400));
	writel(0, core + 0x400);
}

static int z50_usb_bringup(void *data)
{'''.replace('NL"', NL + '"')
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', FN)
    s = sub(s, '''	{
		u32 lo0 = readl(core + 0x400);

		writel(0xa0001000, core + 0x400);
		Z50_USB_STEP("r17: GEVNTADR write test''', '''	z50_usb_regtest(core);
	{
		u32 lo0 = readl(core + 0x400);

		writel(0xa0001000, core + 0x400);
		Z50_USB_STEP("r17: GEVNTADR write test''')
    s = sub(s, 'static int pll_fix = 1;', 'static int pll_fix;')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r18' if", "'kit': 'linux-r19' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r18'", "'out' / 'linux-r19'").replace('(out/linux-r18)', '(out/linux-r19)'))
print('kit ok')
