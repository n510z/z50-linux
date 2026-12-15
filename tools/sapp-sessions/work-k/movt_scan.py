"""Thumb-2 MOVT Rd,#hi hits in eg.bin with the preceding MOVW and the following loads/stores."""
import struct, sys, bisect, csv, capstone
B = 0x10020000
d = open('eg.bin', 'rb').read()
funcs = []
for r in csv.DictReader(open('INDEX.csv', encoding='utf-8', errors='replace')):
    try: funcs.append((int(r['addr'], 16), r['name'], r['module']))
    except ValueError: pass
funcs.sort(); st = [f[0] for f in funcs]
own = lambda a: '%s %s' % funcs[bisect.bisect_right(st, a) - 1][1:]
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
for hi in [int(x, 16) for x in sys.argv[1:]]:
    imm4, i, imm3, imm8 = hi >> 12, (hi >> 11) & 1, (hi >> 8) & 7, hi & 0xff
    w1 = 0xf2c0 | (i << 10) | imm4
    for o in range(0, 0x1c00000, 2):
        h1, h2 = struct.unpack_from('<HH', d, o)
        if h1 == w1 and (h2 & 0x70ff) == ((imm3 << 12) | imm8) and not (h2 & 0x8000):
            a = B + o
            txt = [f'{x.mnemonic} {x.op_str}' for x in md.disasm(d[o - 8:o + 40], a - 8)]
            print(hex(a), own(a), '|', '; '.join(txt[:12]))
