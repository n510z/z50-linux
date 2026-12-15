"""linux-r10: the real USB power-up of stock EG 2.60 (FUN_1033175e, called from boot via FUN_1030b8aa):
  [0x0428101C] = 0x11                          GPIO-block register 7 (FUN_101d91da(gpio, 7, 0x11))
  [0x2B100000] = 0                              USB PHY + controller resets asserted (FUN_10330770(h,1,1))
  [0x2B100008] = 0, [0x2B10000C] = 0            (FUN_10330794)
  [0x2B100004] = 0                              (FUN_10330786(h,1))
  [0x2B100008] = 1, [0x2B10000C] = 0
  [0x2B100000] = 0x101                          resets released (FUN_10330770(h,0,0))
Camera run 8 read [0x2B100000] = 0: on the SAPP path USB is held in reset, so every 0x2AA... access
aborted. Camera run 9: the r8/r9 [0x28000000] bit 3 (that is the external-interrupt init FUN_103303c2,
not USB) made the next 0x2AA access hang the CPU - reverted.
The bring-up now runs in a kthread 35 s after late init (the card log already goes through mmcblk0),
with a pause after every logged step, so a bus hang still leaves the last step on the card."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
a = s.index('/*\n * linux-r8: camera run 7')
b = s.index('late_initcall(z50_usb_start);\n') + len('late_initcall(z50_usb_start);\n')

NEW = r'''/*
 * linux-r10: USB power-up exactly as stock EG 2.60 FUN_1033175e (see the camera runs 7-9 notes in
 * the r10 edit script): GPIO-block register [0x0428101C] = 0x11, then the USB reset/control block
 * 0x2B100000 (+0 resets, +4, +8, +C), and only then the DWC3 at 0x2AA00000.
 * Every step is logged and followed by a pause so that the card log (mmcblk0 flusher) catches up.
 */
#define Z50_USB_STEP(fmt, ...) do { pr_notice("z50: usb: " fmt "\n", ##__VA_ARGS__); msleep(700); } while (0)

static void z50_usb_irq_route(void __iomem *exiu)
{
	bool ok;

	z50_probe_readl(exiu, &ok);
	if (!ok)
		return;
	writel(readl(exiu) | 0x10, exiu);
	writel(readl(exiu + 0xc) & ~0x300u, exiu + 0xc);
	writel(0x300, exiu + 8);
	dsb(sy);
	Z50_USB_STEP("irq unit 0x2b000000: +0 %#x +4 %#x +8 %#x +c %#x +14 %#x +18 %#x",
		     readl(exiu), readl(exiu + 4), readl(exiu + 8), readl(exiu + 0xc), readl(exiu + 0x14),
		     readl(exiu + 0x18));
}

static int z50_usb_bringup(void *data)
{
	struct device_node *np = data;
	void __iomem *glue, *rst, *phy, *core, *exiu, *pin;
	u32 v, id;
	bool ok;
	int i;

	msleep(35000);
	glue = z50_map(0x2aa20000);
	rst = z50_map(0x2b100000);
	phy = z50_map(0x2aa31080);
	core = z50_map(0x2aa0c000);
	exiu = z50_map(0x2b000000);
	pin = z50_map(0x0428101c);
	if (!glue || !rst || !phy || !core || !exiu || !pin) {
		pr_notice("z50: usb: ioremap failed\n");
		return -ENOMEM;
	}
	{
		u32 p = z50_probe_readl(pin, &ok);
		bool ok1, ok2, ok3, ok4;
		u32 r0 = z50_probe_readl(rst, &ok1), r4 = z50_probe_readl(rst + 4, &ok2);
		u32 r8 = z50_probe_readl(rst + 8, &ok3), rc = z50_probe_readl(rst + 0xc, &ok4);

		Z50_USB_STEP("before: 0x0428101c %s %#x; 0x2b100000 +0 %#x +4 %#x +8 %#x +c %#x (%s)",
			     ok ? "=" : "ABORT", p, r0, r4, r8, rc, ok1 && ok2 && ok3 && ok4 ? "ok" : "ABORT");
		if (!ok || !ok1) {
			Z50_USB_STEP("control registers not readable, USB skipped");
			return 0;
		}
	}
	writel(0x11, pin);			/* FUN_101d91da(gpio, 7, 0x11) */
	writel(0, rst);				/* FUN_10330770(h, 1, 1): resets asserted */
	writel(0, rst + 8);			/* FUN_10330794(h, {0, 0, 0}) */
	writel(0, rst + 0xc);
	writel(0, rst + 4);			/* FUN_10330786(h, 1) */
	writel(1, rst + 8);			/* FUN_10330794(h, {1, 0, 0}) */
	writel(0, rst + 0xc);
	dsb(sy);
	mdelay(1);
	writel(0x101, rst);			/* FUN_10330770(h, 0, 0): resets released */
	dsb(sy);
	mdelay(5);
	Z50_USB_STEP("power-up done: 0x0428101c %#x; 0x2b100000 +0 %#x +4 %#x +8 %#x +c %#x; next: probe 0x2aa20000",
		     readl(pin), readl(rst), readl(rst + 4), readl(rst + 8), readl(rst + 0xc));
	{
		static const u32 pa[] = { 0x2aa20000, 0x2aa20008, 0x2aa20800, 0x2aa0c120, 0x2aa31080 };
		void __iomem *va[] = { glue, glue + 8, glue + 0x800, core + 0x120, phy };
		bool any = false;

		for (i = 0; i < ARRAY_SIZE(pa); i++) {
			v = z50_probe_readl(va[i], &ok);
			Z50_USB_STEP("probe %#x: %s %#x", pa[i], ok ? "read" : "EXTERNAL ABORT", v);
			any |= !ok;
		}
		if (any) {
			Z50_USB_STEP("the USB block still aborts after the reset release, USB skipped");
			return 0;
		}
	}
	/* FUN_103697ca: glue clocks, controller reset pulse, PIPE/PHY settings */
	v = readl(glue);
	writel((v & ~0xfu) | 3, glue);
	writel(0x100, rst);
	mdelay(1);
	writel(0x101, rst);
	mdelay(1);
	Z50_USB_STEP("glue +0 %#x -> %#x, controller reset pulsed; glue +8 %#x +0x800 %#x", v, readl(glue),
		     readl(glue + 8), readl(glue + 0x800));
	id = readl(core + 0x120);
	Z50_USB_STEP("GSNPSID = %#x GCTL = %#x GUSB2PHYCFG = %#x GUSB3PIPECTL = %#x DCTL = %#x",
		     id, readl(core + 0x110), readl(core + 0x200), readl(core + 0x2c0), readl(core + 0x704));
	writel(readl(core + 0x2c0) & ~0x58000u, core + 0x2c0);
	writel(0x1026, phy);
	writel(1, phy + 4);
	v = readl(glue + 8);
	writel(((v & ~0x3fu) | 0x10) & ~0x80000040u, glue + 8);
	if ((id & 0xffff0000) != 0x55330000 && (id & 0xffff0000) != 0x33310000) {
		Z50_USB_STEP("no DWC3 ID, USB stays off");
		return 0;
	}
	z50_usb_irq_route(exiu);
	Z50_USB_STEP("DWC3 revision %#x, creating the controller (dwc3 + g_serial ttyGS0)", id);
	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	for (i = 0; i < 6; i++) {
		Z50_USB_STEP("t+%ds: DSTS %#x DCTL %#x GSTS %#x DEVTEN %#x", i * 5, readl(core + 0x70c),
			     readl(core + 0x704), readl(core + 0x118), readl(core + 0x708));
		msleep(4300);
	}
	return 0;
}

static int __init z50_usb_start(void)
{
	struct device_node *np = of_find_compatible_node(NULL, NULL, "nikon,z50-usb-glue");

	if (np && z50_on_camera())
		kthread_run(z50_usb_bringup, np, "z50usb");
	return 0;
}
late_initcall(z50_usb_start);
'''
s = s[:a] + NEW + s[b:]
# r9 shadow stays (gate_keep = 0 now: nothing sets bit 3 any more)
assert 'gate_keep = 0x8' not in s
put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r9' if", "'kit': 'linux-r10' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r9'", "'out' / 'linux-r10'").replace('(out/linux-r9)', '(out/linux-r10)'))
ub = L / 'sapp/run_kernel_unicorn.py'
u = ub.read_text(encoding='utf-8')
if '0x4281000' not in u:
    old = '        u.mmio_map(0x2b000000, 0x1000, self.rd_usb, 0x2b000000, self.wr_usb, 0x2b000000)\n'
    assert old in u
    u = u.replace(old, old + '        u.mmio_map(0x4281000, 0x1000, self.rd_usb, 0x4281000, self.wr_usb, 0x4281000)\n')
    put(ub, u)
print('kit ok')
