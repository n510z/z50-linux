"""linux-r15 (camera run 14: the PC said "USB device not recognized" - the gadget pulled D+ up but did
not answer the descriptor request). Most likely the DWC3 interrupt never reaches the GIC on the SAPP
path. r15:
 - a poller kthread: when GEVNTCOUNT(0) holds events and SPI 236 is not pending, it sets the SPI
   pending in GICD_ISPENDR, so the dwc3 handler runs even if the line is wired or routed elsewhere
   (usb_poll param, default 1);
 - the first snapshots of GICD_ISPENDR SPI words while events wait show the real INTID;
 - status every second for the first 20 s after the controller starts, then every 5 s:
   DSTS, DCTL, GEVNTCOUNT, the dwc3 IRQ count and how often the poller kicked."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_usb_poller' not in s:
    s = sub(s, '#include <linux/moduleparam.h>\n',
            '#include <linux/moduleparam.h>\n#include <linux/of_irq.h>\n#include <linux/kernel_stat.h>\n')
    POLL = r'''/*
 * linux-r15: camera run 14 - "USB device not recognized" on the PC. If the DWC3 interrupt does not
 * reach the GIC on the SAPP path, the poller makes SPI 236 pending by software whenever event
 * buffer 0 holds events, so the dwc3 handler still runs.
 */
static int usb_poll = 1;
module_param(usb_poll, int, 0644);
static void __iomem *usb_core, *usb_gicd;
static unsigned int usb_kicks, usb_snaps;
static u32 usb_snap[4][3];

#define Z50_USB_SPI	236

static int z50_usb_poller(void *unused)
{
	u32 bit = BIT(Z50_USB_SPI % 32), reg = 0x200 + (Z50_USB_SPI / 32) * 4;

	for (;;) {
		if (READ_ONCE(usb_poll) && (readl(usb_core + 0x40c) & 0xfffc) &&
		    !(readl(usb_core + 0x408) & BIT(31)) && !(readl(usb_gicd + reg) & bit)) {
			if (usb_snaps < ARRAY_SIZE(usb_snap)) {
				usb_snap[usb_snaps][0] = readl(usb_gicd + 0x218);
				usb_snap[usb_snaps][1] = readl(usb_gicd + 0x21c);
				usb_snap[usb_snaps][2] = readl(usb_gicd + 0x220);
				usb_snaps++;
			}
			writel(bit, usb_gicd + reg);
			usb_kicks++;
		}
		usleep_range(400, 800);
	}
	return 0;
}

static int z50_usb_bringup(void *data)
{'''
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', POLL)
    old = '''	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	for (i = 0; i < 6; i++) {
		Z50_USB_STEP("t+%ds: DSTS %#x DCTL %#x GSTS %#x DEVTEN %#x", i * 5, readl(core + 0x70c),
			     readl(core + 0x704), readl(core + 0x118), readl(core + 0x708));
		msleep(4300);
	}
	return 0;
}
'''
    new = '''	usb_core = core + 0xc000;	/* core maps 0x2aa0c000: GEVNTCOUNT(0) 0x2aa0c40c */
	usb_core = core;
	usb_gicd = z50_map(0x04301000);
	if (usb_gicd) {
		Z50_USB_STEP("GIC SPI 192..287 enable %#x %#x %#x pending %#x %#x %#x; poller %s",
			     readl(usb_gicd + 0x118), readl(usb_gicd + 0x11c), readl(usb_gicd + 0x120),
			     readl(usb_gicd + 0x218), readl(usb_gicd + 0x21c), readl(usb_gicd + 0x220),
			     usb_poll ? "on" : "off");
		kthread_run(z50_usb_poller, NULL, "z50usbpoll");
	}
	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	{
		struct device_node *c = of_get_next_child(np, NULL);
		int virq = c ? irq_of_parse_and_map(c, 0) : 0;
		unsigned int t, printed = 0;

		for (t = 0; t <= 120; t += t < 20 ? 1 : 5) {
			pr_notice("z50: usb: t+%us: DSTS %#x DCTL %#x GEVNTCOUNT %#x GEVNTSIZ %#x irq %d count %u kicks %u\\n",
				  t, readl(core + 0x70c), readl(core + 0x704), readl(core + 0x40c), readl(core + 0x408),
				  virq, virq > 0 ? kstat_irqs_usr(virq) : 0, usb_kicks);
			while (printed < usb_snaps) {
				pr_notice("z50: usb: events waiting, GIC SPI pending 192..287: %#x %#x %#x\\n",
					  usb_snap[printed][0], usb_snap[printed][1], usb_snap[printed][2]);
				printed++;
			}
			msleep(t < 20 ? 1000 : 5000);
		}
	}
	return 0;
}
'''
    s = sub(s, old, new)
    s = s.replace('	usb_core = core + 0xc000;	/* core maps 0x2aa0c000: GEVNTCOUNT(0) 0x2aa0c40c */\n', '')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r14' if", "'kit': 'linux-r15' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r14'", "'out' / 'linux-r15'").replace('(out/linux-r14)', '(out/linux-r15)'))
print('kit ok')
