"""linux-r22 (camera run 21 + stock S70L read of the same pages): 0x042xxxxx registers that differ
stock vs SAPP: 0x0426a000 +0 0x1f vs 0xf, +0x10 0 vs 1; 0x04287000 +0 0x3110 vs 0, +8 1 vs 0,
+c/+14/+18 0x3c vs 0x3f; 0x04280000 +0x24 1 vs 0, +0x34 0x50000000 vs 0; 0x04251000 +0 0x11000000 vs 0.
r22: before the dwc3 probe, set them to the stock value one by one (card-log line before each write),
and after each test whether the DWC3 RAM window 0x2aa10040 and GEVNTADR take a write. Stops at the first
step that brings the RAM up. The r21 scan is off (it hangs at 0x04290000)."""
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
if 'z50_usb_ramfix' not in s:
    FN = r'''/* linux-r22: stock values of the 0x042xxxxx registers that differ under SAPP, one by one */
static int ramfix = 1;
module_param(ramfix, int, 0644);

static bool z50_usb_ramtest(void __iomem *core, const char *what)
{
	void __iomem *ram = ioremap(0x2aa10000, 0x1000);
	u32 old, got = 0, lo0, lo;

	if (ram) {
		old = readl(ram + 0x40);
		writel(0x5a5aa5a5, ram + 0x40);
		got = readl(ram + 0x40);
		writel(old, ram + 0x40);
		iounmap(ram);
	}
	lo0 = readl(core + 0x400);
	writel(0xa0001000, core + 0x400);
	lo = readl(core + 0x400);
	writel(lo0, core + 0x400);
	pr_notice("z50: usb: r22 after %s: RAM 0x2aa10040 reads %#x (%s), GEVNTADR takes %#xNL", what, got,
		  got == 0x5a5aa5a5 ? "RAM ALIVE" : "dead", lo);
	return got == 0x5a5aa5a5 || lo == 0xa0001000;
}

static void z50_usb_ramfix(void __iomem *core)
{
	static const struct { u32 pa, off, val; bool or; const char *name; } t[] = {
		{ 0x0426a000, 0x00, 0x10, true, "0x0426a000 +0 |= 0x10 (stock 0x1f)" },
		{ 0x0426a000, 0x10, 0x0, false, "0x0426a000 +0x10 = 0 (stock 0)" },
		{ 0x04287000, 0x0c, 0x3c, false, "0x04287000 +0xc = 0x3c" },
		{ 0x04287000, 0x14, 0x3c, false, "0x04287000 +0x14 = 0x3c" },
		{ 0x04287000, 0x18, 0x3c, false, "0x04287000 +0x18 = 0x3c" },
		{ 0x04287000, 0x08, 0x1, false, "0x04287000 +8 = 1" },
		{ 0x04287000, 0x00, 0x3110, false, "0x04287000 +0 = 0x3110" },
		{ 0x04280000, 0x24, 0x1, false, "0x04280000 +0x24 = 1" },
		{ 0x04280000, 0x34, 0x50000000, false, "0x04280000 +0x34 = 0x50000000" },
		{ 0x04251000, 0x00, 0x11000000, false, "0x04251000 +0 = 0x11000000" },
	};
	u32 i, v;

	if (!ramfix)
		return;
	if (z50_usb_ramtest(core, "nothing (baseline)"))
		return;
	for (i = 0; i < ARRAY_SIZE(t); i++) {
		void __iomem *p = ioremap(t[i].pa, 0x100);

		if (!p)
			continue;
		v = readl(p + t[i].off);
		Z50_USB_STEP("r22 next: %s, now %#x", t[i].name, v);
		writel(t[i].or ? v | t[i].val : t[i].val, p + t[i].off);
		mdelay(2);
		pr_notice("z50: usb: r22 %s: reads %#x; page +0..+0x1c %x %x %x %x %x %x %x %xNL", t[i].name,
			  readl(p + t[i].off), readl(p), readl(p + 4), readl(p + 8), readl(p + 0xc), readl(p + 0x10),
			  readl(p + 0x14), readl(p + 0x18), readl(p + 0x1c));
		iounmap(p);
		if (z50_usb_ramtest(core, t[i].name)) {
			Z50_USB_STEP("r22: USB RAM came up after: %s", t[i].name);
			return;
		}
	}
	Z50_USB_STEP("r22: no step brought the USB RAM up");
}

static int z50_usb_bringup(void *data)
{'''.replace('NL"', NL + '"')
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', FN)
    s = sub(s, '\tz50_usb_map20();\n', '\tz50_usb_ramfix(core);\n')
    s = sub(s, 'static void z50_usb_map20(void)', 'static void __maybe_unused z50_usb_map20(void)')
    s = sub(s, 'static int scan042 = 1;', 'static int scan042;')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r21' if", "'kit': 'linux-r22' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r21'", "'out' / 'linux-r22'").replace('(out/linux-r21)', '(out/linux-r22)'))
print('kit ok')
