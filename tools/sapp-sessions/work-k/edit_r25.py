"""linux-r25 (doc 35 of mv10 + our own dumps): RAM_PD of the SoC SRAM domains is at 0x04281058/0x0428105C
(EG helper 0x101d95d2: bit set = SRAM domain powered down). Stock S70L read both as 0, SAPP (run 11) reads
0x61c80040 / 0x1 -> the DWC3 SRAM is unpowered, hence dead GEVNTADR/DEPCMDPAR/0x2aa10000 and code 43.
r25: clear both before the USB reset release, delay, then RAM test; dump 0x04281000 and 0x2b100040.. ;
the r24 page scan is off (one change per run)."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
NL = chr(92) + 'n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'static int rampd' not in s:
    s = sub(s, 'static int scan042 = 1;', 'static int scan042;')
    helper = '''/* linux-r25: RAM_PD (EG 0x101d95d2/0x101d961c): bit = SRAM domain powered down; stock 0/0, SAPP 0x61c80040/1 */
static int rampd = 1;
module_param(rampd, int, 0644);

static void z50_usb_dumpw(const char *what, u32 pa, u32 len)
{
	void __iomem *p = ioremap(pa, len);
	u32 i, j, w[8];
	bool ok = true;

	if (!p)
		return;
	for (i = 0; i < len && ok; i += 0x20) {
		u32 nz = 0;

		for (j = 0; j < 8; j++) {
			w[j] = z50_probe_readl(p + i + 4 * j, &ok);
			if (!ok)
				break;
			nz |= w[j];
		}
		if (!ok)
			pr_notice("z50: usb: r25 %s %08x: abort at +%#x" NL, what, pa + i, 4 * j);
		else if (nz)
			pr_notice("z50: usb: r25 %s %08x: %08x %08x %08x %08x %08x %08x %08x %08x" NL, what, pa + i,
				  w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
	}
	iounmap(p);
}

static void z50_usb_rampd(void)
{
	void __iomem *pd = ioremap(0x04281000, 0x100);
	u32 a, b;

	if (!pd)
		return;
	a = readl(pd + 0x58);
	b = readl(pd + 0x5c);
	if (!rampd) {
		Z50_USB_STEP("r25: RAM_PD 0x04281058 %#x 0x0428105c %#x left alone (rampd=0)", a, b);
		iounmap(pd);
		return;
	}
	Z50_USB_STEP("r25: RAM_PD 0x04281058 %#x 0x0428105c %#x; next: clear both (stock 0 = all SRAM powered)", a, b);
	writel(0, pd + 0x58);
	writel(0, pd + 0x5c);
	dsb(sy);
	udelay(100);
	mdelay(5);
	Z50_USB_STEP("r25: RAM_PD now 0x04281058 %#x 0x0428105c %#x", readl(pd + 0x58), readl(pd + 0x5c));
	iounmap(pd);
}

static int z50_usb_bringup(void *data)
{'''
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', helper)
    s = sub(s, '\twritel(0x11, pin);\t\t\t/* FUN_101d91da(gpio, 7, 0x11) */',
            '\tz50_usb_rampd();\n\twritel(0x11, pin);\t\t\t/* FUN_101d91da(gpio, 7, 0x11) */')
    s = sub(s, '\tz50_usb_irq_route(exiu);\n',
            '\tz50_usb_ramtest(core, "r25 RAM_PD clear + reset release");\n'
            '\tz50_usb_dumpw("sysctl", 0x04281000, 0x80);\n'
            '\tz50_usb_dumpw("rst", 0x2b100000, 0x100);\n'
            '\tz50_usb_dumpw("ram", 0x2aa10000, 0x40);\n'
            '\tz50_usb_dumpw("phy", 0x2aa31100, 0x20);\n'
            '\tz50_usb_dumpw("phy2", 0x2aa32100, 0x20);\n'
            '\tz50_usb_dumpw("hwparams", 0x2aa0c140, 0x20);\n'
            '\tz50_usb_irq_route(exiu);\n')
    put(st, s)
print('z50-stages.c ok')
bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r24' if", "'kit': 'linux-r25' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r24'", "'out' / 'linux-r25'").replace('(out/linux-r24)', '(out/linux-r25)'))
print('kit ok')
