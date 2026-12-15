"""linux-r12: USB = stock FUN_103303c2 ([0x28000000]=0xF incl. bit 3, [0x2B000004]=0x3C) FOLLOWED BY the
FUN_1033175e reset release, then the probes. r9 had bit 3 without the reset release (read hung, block clocked
but in reset); r10/r11 had the reset release without bit 3 (abort). The SAPP register dump is dropped."""
from pathlib import Path
L = Path(r'Z:\proshivka\линукс')
def put(p, s): p.write_text(s, encoding='utf-8', newline='\n')
st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
old = '\tmsleep(35000);\n\tz50_dump_sapp_state();\n'
assert s.count(old) == 1
s = s.replace(old, '\tmsleep(35000);\n', 1)
old2 = '\twritel(0x11, pin);\t\t\t/* FUN_101d91da(gpio, 7, 0x11) */\n'
assert s.count(old2) == 1
new2 = r'''	{
		unsigned long flags;
		bool ok4;
		u32 e4 = z50_probe_readl(exiu + 4, &ok4);

		raw_spin_lock_irqsave(&klog_lock, flags);
		gate_keep = 0x8;			/* FUN_103303c2: [0x28000000] = 0xF */
		writel(readl(gate) | 0xf, gate);
		dsb(sy);
		raw_spin_unlock_irqrestore(&klog_lock, flags);
		if (ok4)
			writel(0x3c, exiu + 4);		/* FUN_103303c2: [0x2B000004] = 0x3C */
		dsb(sy);
		mdelay(2);
		Z50_USB_STEP("r12: gate 0x28000000 |= 0xf (bit 3 kept), 0x2b000004 %#x -> %#x; next: reset release",
			     e4, ok4 ? readl(exiu + 4) : 0);
	}
''' + old2
s = s.replace(old2, new2, 1)
put(st, s)
print('z50-stages.c ok')
bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r11' if", "'kit': 'linux-r12' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r11'", "'out' / 'linux-r12'").replace('(out/linux-r11)', '(out/linux-r12)'))
print('kit ok')
