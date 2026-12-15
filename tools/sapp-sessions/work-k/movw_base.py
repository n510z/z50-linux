"""Thumb-2 mov.w Rd,#BASE (modified immediate) hits in eg.bin + the str/ldr offsets that follow."""
import struct, sys, bisect, csv, collections, capstone
B = 0x10020000
d = open('eg.bin', 'rb').read()
funcs = []
for r in csv.DictReader(open('INDEX.csv', encoding='utf-8', errors='replace')):
    try: funcs.append((int(r['addr'], 16), int(r['size'] or 0), r['name'], r['module']))
    except ValueError: pass
funcs.sort(); st = [f[0] for f in funcs]
def own(a):
    i = bisect.bisect_right(st, a) - 1
    f = funcs[i]; return f'{f[2]} {f[3]}'
imm8 = int(sys.argv[1], 16)   # e.g. 20 for 0x28000000, 2c for 0x2b000000 (rot 10)
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
for o in range(0, 0x1c00000, 2):
    h1, h2 = struct.unpack_from('<HH', d, o)
    if h1 == 0xf04f and (h2 & 0x70ff) == (0x5000 | imm8):
        a = B + o; rd = (h2 >> 8) & 0xf
        acc = []
        for i in md.disasm(d[o:o + 48], a):
            if i.mnemonic.startswith(('str', 'ldr')) and f'[r{rd}' in i.op_str:
                acc.append(f'{i.mnemonic} {i.op_str}')
        print(hex(a), f'r{rd}', own(a), '|', '; '.join(acc[:6]))
