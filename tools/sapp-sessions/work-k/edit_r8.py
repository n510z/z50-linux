"""linux-r8: USB power-on as stock EG 2.60 does it (FUN_10528b7c(2) -> FUN_103303c2:
[0x28000000] = 0xF, [0x2B000004] = 0x3C, then FUN_10368f98 routes INTID 236 in the 0x2B000000 unit),
the PIO card console keeps the extra gate bits, no console=ttyGS0 (camera run 7)."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'linux-r8' not in s:
    s = sub(s, '\tg = readl(gate);\n\twritel(7, gate);\n',
            '\tg = readl(gate);\n\twritel(g | 7, gate);\t/* linux-r8: keep bit 3 (USB, set by z50_usb_power) */\n')
    s = sub(s, '\twritel(7, gate);\t\t/* stays open from here on: the driver owns the host */\n',
            '\twritel(readl(gate) | 7, gate);\t/* stays open from here on: the driver owns the host */\n')
    POWER = r'''
/*
 * linux-r8: camera run 7 - every USB register aborted. Stock EG 2.60 powers USB in
 * FUN_10528b7c(2) -> FUN_103303c2 before the USB driver starts:
 *   [0x28000000] = 0xF   (the SD host gate uses bits 0-2; bit 3 is the USB block)
 *   [0x2B000004] = 0x3C
 * and FUN_10368f98 then routes the USB interrupt (INTID 236) through the 0x2B000000 unit:
 *   [0x2B000000] |= 0x10, [0x2B00000C] &= ~0x300, [0x2B000008] = 0x300   (channel 2)
 * The gate is shared with the PIO card console, so it is changed under klog_lock.
 */
static void z50_usb_power(void __iomem *exiu)
{
	unsigned long flags;
	u32 g0, g1, e0, e4, e4b;
	bool ok0, ok4;

	e0 = z50_probe_readl(exiu, &ok0);
	e4 = z50_probe_readl(exiu + 4, &ok4);
	raw_spin_lock_irqsave(&klog_lock, flags);
	g0 = readl(gate);
	writel(g0 | 0xf, gate);
	dsb(sy);
	g1 = readl(gate);
	raw_spin_unlock_irqrestore(&klog_lock, flags);
	e4b = e4;
	if (ok4) {
		writel(0x3c, exiu + 4);
		dsb(sy);
		e4b = readl(exiu + 4);
	}
	mdelay(2);
	pr_notice("z50: usb: power: gate 0x28000000 %#x -> %#x; 0x2b000000 %s %#x; 0x2b000004 %s %#x -> %#x\n",
		  g0, g1, ok0 ? "=" : "ABORT", e0, ok4 ? "=" : "ABORT", e4, e4b);
}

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
	pr_notice("z50: usb: irq unit 0x2b000000: +0 %#x +4 %#x +8 %#x +c %#x +14 %#x +18 %#x\n",
		  readl(exiu), readl(exiu + 4), readl(exiu + 8), readl(exiu + 0xc), readl(exiu + 0x14),
		  readl(exiu + 0x18));
}

'''
    s = sub(s, 'static int __init z50_usb_start(void)\n', POWER.lstrip('\n') + 'static int __init z50_usb_start(void)\n')
    s = sub(s, '\tvoid __iomem *glue, *rst, *phy, *core;\n\tu32 v, id;\n',
            '\tvoid __iomem *glue, *rst, *phy, *core, *exiu;\n\tu32 v, id;\n')
    s = sub(s, '\tcore = z50_map(0x2aa0c000);\n\tif (!glue || !rst || !phy || !core)\n\t\treturn -ENOMEM;\n',
            '\tcore = z50_map(0x2aa0c000);\n\texiu = z50_map(0x2b000000);\n'
            '\tif (!glue || !rst || !phy || !core || !exiu)\n\t\treturn -ENOMEM;\n\tz50_usb_power(exiu);\n')
    s = sub(s, '\tpr_notice("z50: usb: DWC3 revision %#x, creating the controller (dwc3 + g_serial, console ttyGS0)\\n", id);\n',
            '\tz50_usb_irq_route(exiu);\n'
            '\tpr_notice("z50: usb: DWC3 revision %#x, creating the controller (dwc3 + g_serial ttyGS0)\\n", id);\n')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r7' if", "'kit': 'linux-r8' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r7'", "'out' / 'linux-r8'").replace('(out/linux-r7)', '(out/linux-r8)'))
ub = L / 'sapp/run_kernel_unicorn.py'
u = ub.read_text(encoding='utf-8')
if '0x2b000000, 0x1000' not in u:
    u = sub(u, '        u.mmio_map(0x2b100000, 0x1000, self.rd_usb, 0x2b100000, self.wr_usb, 0x2b100000)\n',
            '        u.mmio_map(0x2b100000, 0x1000, self.rd_usb, 0x2b100000, self.wr_usb, 0x2b100000)\n'
            '        u.mmio_map(0x2b000000, 0x1000, self.rd_usb, 0x2b000000, self.wr_usb, 0x2b000000)\n')
    put(ub, u)
print('kit ok')
