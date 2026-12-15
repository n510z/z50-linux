"""linux-r17 (camera run 16): GEVNTADR read 0:0 while GEVNTSIZ held 0x1000 - the event buffer address
written by dwc3_event_buffers_setup() after the soft-connect core soft reset did not stick, so the core
never wrote an event. Glue +4, GSBUSCFG0/1 and PHY 0x2aa31004..14 already equal stock (stages a/b
changed nothing); the 0x20016000 windows (all zero under SAPP) kill the bus when set (stage c).
r17: dwc3 writes the event buffer until the address reads back (log line 'z50: event buffer'),
z50 checks before the controller is created whether GEVNTADR takes a write at all; stages removed."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
S = Path(__file__).resolve().parent.parent
NL = '\\n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


# 1. dwc3 core patch appended to share/dwc3-z50.py (runs in the VM on drivers/usb/dwc3/core.c)
dp = S / 'share' / 'dwc3-z50.py'
d = dp.read_text()
if 'dwc3 core ok' not in d:
    add = '''
p2 = sys.argv[1].replace('gadget.c', 'core.c')
c = open(p2).read()
old2 = """	evt = dwc->ev_buf;
	evt->lpos = 0;
	dwc3_writel(dwc->regs, DWC3_GEVNTADRLO(0),
			lower_32_bits(evt->dma));
	dwc3_writel(dwc->regs, DWC3_GEVNTADRHI(0),
			upper_32_bits(evt->dma));
	dwc3_writel(dwc->regs, DWC3_GEVNTSIZ(0),
			DWC3_GEVNTSIZ_SIZE(evt->length));
"""
new2 = """	evt = dwc->ev_buf;
	evt->lpos = 0;
	{
		/*
		 * z50: camera run 16 read GEVNTADR 0:0 with GEVNTSIZ set after the soft reset of
		 * soft connect, so the core never wrote an event. Write until the address sticks.
		 */
		int tries;

		for (tries = 1; tries <= 200; tries++) {
			dwc3_writel(dwc->regs, DWC3_GEVNTADRLO(0), lower_32_bits(evt->dma));
			dwc3_writel(dwc->regs, DWC3_GEVNTADRHI(0), upper_32_bits(evt->dma));
			dwc3_writel(dwc->regs, DWC3_GEVNTSIZ(0), DWC3_GEVNTSIZ_SIZE(evt->length));
			if (dwc3_readl(dwc->regs, DWC3_GEVNTADRLO(0)) == lower_32_bits(evt->dma))
				break;
			udelay(50);
		}
		dev_info(dwc->dev, "z50: event buffer %#llx len %u: GEVNTADR reads %#x:%#x SIZ %#x after %d writes, DCTL %#xNL",
			 (unsigned long long)evt->dma, evt->length, dwc3_readl(dwc->regs, DWC3_GEVNTADRHI(0)),
			 dwc3_readl(dwc->regs, DWC3_GEVNTADRLO(0)), dwc3_readl(dwc->regs, DWC3_GEVNTSIZ(0)), tries,
			 dwc3_readl(dwc->regs, DWC3_DCTL));
	}
"""
if 'z50: camera run 16' not in c:
    assert c.count(old2) == 1
    c = c.replace(old2, new2)
    open(p2, 'w').write(c)
print('dwc3 core ok')
'''.replace('NL"', NL + '"')
    dp.write_text(d.rstrip('\n') + '\n' + add, newline='\n')
print('dwc3 script ok')

# 2. z50-stages.c: drop stages a-c, add a GEVNTADR write test before the controller is created
st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
a = s.index('\tif (z50_usb_events("r16 start", core)) {')
b = s.index('\t\tpr_notice("z50: usb: r16: still no events after stages a-c' + NL + '");\n}\n')
b = b + len('\t\tpr_notice("z50: usb: r16: still no events after stages a-c' + NL + '");\n}\n')
s = s[:a] + '''	z50_usb_state("r17 after populate", core);
	msleep(3000);
	z50_usb_state("r17 +3 s", core);
	pa = readl(core + 0x400);
	if (pa && pfn_valid(PHYS_PFN(pa))) {
		u32 *e = phys_to_virt(pa);

		pr_notice("z50: usb: r17: event buffer %#x first words %#x %#x %#x %#xNL", pa, e[0], e[1], e[2], e[3]);
	}
}
'''.replace('NL"', NL + '"') + s[b:]
s = sub(s, '\tvoid __iomem *phyb = phy - 0x80, *bus;\n\tu32 pa, i;\n', '\tu32 pa;\n')
s = sub(s, '\tstatic const u32 phy_stock[][2]', '\tstatic const u32 __maybe_unused phy_stock[][2]')
s = sub(s, '\tstatic const u32 win[][2]', '\tstatic const u32 __maybe_unused win[][2]')
s = sub(s, '\tz50_dump_region(0x20016000, 0x40);\n\tz50_dump_region(0x20016d40, 0x20);\n', '')
s = sub(s, '''	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	z50_usb_tryfix(core, glue, phy);
''', '''	{
		u32 lo0 = readl(core + 0x400);

		writel(0xa0001000, core + 0x400);
		Z50_USB_STEP("r17: GEVNTADR write test: was %#x, wrote 0xa0001000, reads %#x; DCTL %#x",
			     lo0, readl(core + 0x400), readl(core + 0x704));
		writel(lo0, core + 0x400);
	}
	Z50_USB_STEP("of_platform_populate: %d", of_platform_populate(np, NULL, NULL, NULL));
	z50_usb_tryfix(core, glue, phy);
''')
put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r16' if", "'kit': 'linux-r17' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r16'", "'out' / 'linux-r17'").replace('(out/linux-r16)', '(out/linux-r17)'))
print('kit ok')
