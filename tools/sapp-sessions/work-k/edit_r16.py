"""linux-r16 (camera run 15): the host sends SOFs for 15 s (DSTS frame number runs, HS, link ON) and then
suspends, but GEVNTCOUNT stays 0: the DWC3 never wrote a single event (not even USB reset / conndone)
into the event buffer, so the IRQ path was never the problem. Event writes are DMA from the core:
something on the SAPP path blocks the core's bus master or its configuration differs from stock.
r16 dumps the candidates, then tries stock values one stage at a time, each followed by a soft
disconnect/connect (DCTL run/stop) and an event check:
  a. glue 0x2aa20004 = 0x1c1c7f05, GSBUSCFG0 = 0x1, GSBUSCFG1 = 0x300 (stock S70L dump)
  b. PHY 0x2aa31004..14 = stock S70L dump values
  c. 0x20016000 address windows exactly as EG boot (0x1002bdc4..0x1002be40)
It stops at the first stage that makes events flow."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_usb_tryfix' not in s:
    FIX = r'''static void z50_usb_state(const char *tag, void __iomem *core)
{
	pr_notice("z50: usb: %s: DSTS %#x DCTL %#x GSTS %#x GEVNTCOUNT %#x ADR %#x:%#x SIZ %#x GSBUSCFG %#x %#x GCTL %#x DEVTEN %#x DALEPENA %#x\n",
		  tag, readl(core + 0x70c), readl(core + 0x704), readl(core + 0x118), readl(core + 0x40c),
		  readl(core + 0x404), readl(core + 0x400), readl(core + 0x408), readl(core + 0x100),
		  readl(core + 0x104), readl(core + 0x110), readl(core + 0x708), readl(core + 0x720));
}

static bool z50_usb_events(const char *tag, void __iomem *core)
{
	int i;

	for (i = 0; i < 40; i++) {
		if (readl(core + 0x40c) & 0xfffc)
			break;
		msleep(100);
	}
	z50_usb_state(tag, core);
	msleep(600);
	return readl(core + 0x40c) & 0xfffc || READ_ONCE(usb_kicks);
}

static void z50_usb_reconnect(void __iomem *core)
{
	int i;

	writel(readl(core + 0x704) & ~BIT(31), core + 0x704);
	for (i = 0; i < 100 && !(readl(core + 0x70c) & BIT(22)); i++)
		udelay(100);
	msleep(700);
	writel(readl(core + 0x704) | BIT(31), core + 0x704);
}

static void z50_usb_set(void __iomem *base, u32 pa, u32 off, u32 val)
{
	u32 old = readl(base + off);

	if (old != val) {
		writel(val, base + off);
		pr_notice("z50: usb: %#x: %#x -> %#x (reads %#x)\n", pa + off, old, val, readl(base + off));
	}
}

static void z50_usb_tryfix(void __iomem *core, void __iomem *glue, void __iomem *phy)
{
	static const u32 phy_stock[][2] = { { 0x04, 0x2a }, { 0x08, 0x8030300 }, { 0x0c, 0x900 },
					    { 0x10, 0x2a729040 }, { 0x14, 0x4100f000 } };
	static const u32 win[][2] = { { 0x20, 0x40000000 }, { 0x24, 0x80000000 }, { 0x28, 0x40000000 },
				      { 0x2c, 0xc0000000 }, { 0x30, 0x80000000 }, { 0x34, 0 }, { 0x38, 0x30000 },
				      { 0x3c, 0x80000000 }, { 0xd50, 0x40000000 }, { 0xd54, 0x80000000 },
				      { 0xd58, 0x40000000 }, { 0xd5c, 0xc0000000 }, { 0x0, 1 }, { 0xd40, 1 } };
	void __iomem *phyb = phy - 0x80, *bus;
	u32 pa, i;

	z50_dump_region(0x20016000, 0x40);
	z50_dump_region(0x20016d40, 0x20);
	z50_dump_region(0x2aa20000, 0x20);
	z50_dump_region(0x2aa31000, 0x90);
	z50_dump_region(0x2aa0c100, 0x80);
	z50_dump_region(0x2aa0c700, 0x40);
	if (z50_usb_events("r16 start", core)) {
		pr_notice("z50: usb: r16: events flow without changes\n");
		return;
	}
	pa = readl(core + 0x400);
	if (pfn_valid(PHYS_PFN(pa))) {
		u32 *e = phys_to_virt(pa);

		pr_notice("z50: usb: r16: event buffer %#x first words %#x %#x %#x %#x\n", pa, e[0], e[1], e[2], e[3]);
	}
	pr_notice("z50: usb: r16 stage a: glue +4 and GSBUSCFG as stock\n");
	z50_usb_set(glue, 0x2aa20000, 4, 0x1c1c7f05);
	z50_usb_set(core, 0x2aa0c000, 0x100, 0x1);
	z50_usb_set(core, 0x2aa0c000, 0x104, 0x300);
	z50_usb_reconnect(core);
	if (z50_usb_events("r16 after stage a", core)) {
		pr_notice("z50: usb: r16: events flow after stage a\n");
		return;
	}
	pr_notice("z50: usb: r16 stage b: PHY 0x2aa31004..14 as stock\n");
	for (i = 0; i < ARRAY_SIZE(phy_stock); i++)
		z50_usb_set(phyb, 0x2aa31000, phy_stock[i][0], phy_stock[i][1]);
	z50_usb_reconnect(core);
	if (z50_usb_events("r16 after stage b", core)) {
		pr_notice("z50: usb: r16: events flow after stage b\n");
		return;
	}
	bus = ioremap(0x20016000, 0x1000);
	if (!bus)
		return;
	pr_notice("z50: usb: r16 stage c: 0x20016000 windows as EG boot; if the log stops here, this broke the bus\n");
	msleep(2000);
	for (i = 0; i < ARRAY_SIZE(win); i++)
		z50_usb_set(bus, 0x20016000, win[i][0], win[i][1]);
	dsb(sy);
	z50_usb_reconnect(core);
	if (z50_usb_events("r16 after stage c", core))
		pr_notice("z50: usb: r16: events flow after stage c\n");
	else
		pr_notice("z50: usb: r16: still no events after stages a-c\n");
}

static int z50_usb_bringup(void *data)
{'''
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', FIX)
    s = sub(s, '''	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	{
''', '''	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	z50_usb_tryfix(core, glue, phy);
	{
''')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r15' if", "'kit': 'linux-r16' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r15'", "'out' / 'linux-r16'").replace('(out/linux-r15)', '(out/linux-r16)'))
print('kit ok')
