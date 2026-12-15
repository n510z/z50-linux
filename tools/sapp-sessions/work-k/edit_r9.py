"""linux-r9: camera run 8 - [0x28000000] reads back 0 (write-only), so the PIO card console's
"restore the old value" wrote 0 after every sector and dropped the USB bit 3 that z50_usb_power had
set. Keep the extra gate bits in a software shadow (gate_keep) and OR them into every gate write."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'gate_keep' not in s:
    s = sub(s, 'static void __iomem *gate;\n',
            'static void __iomem *gate;\n'
            '/* linux-r9: [0x28000000] reads back 0, so bits that must stay set (bit 3 = USB) live here */\n'
            'static u32 gate_keep;\n')
    s = sub(s, '\twritel(g | 7, gate);\t/* linux-r8: keep bit 3 (USB, set by z50_usb_power) */\n',
            '\twritel(g | 7 | gate_keep, gate);\t/* linux-r9: keep bit 3 (USB) from the shadow */\n')
    s = sub(s, '\twritel(sig, sd + 0x38);\n\twritel(g, gate);\n\treturn err;\n',
            '\twritel(sig, sd + 0x38);\n\twritel(g | gate_keep, gate);\n\treturn err;\n')
    s = sub(s, '\tg0 = readl(gate);\n\twritel(g0 | 0xf, gate);\n',
            '\tg0 = readl(gate);\n\tgate_keep = 0x8;\n\twritel(g0 | 0xf, gate);\n')
    s = sub(s, '\twritel(readl(gate) | 7, gate);\t/* stays open from here on: the driver owns the host */\n',
            '\twritel(readl(gate) | 7 | gate_keep, gate);\t/* stays open from here on: the driver owns the host */\n')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r8' if", "'kit': 'linux-r9' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r8'", "'out' / 'linux-r9'").replace('(out/linux-r8)', '(out/linux-r9)'))
print('kit ok')
