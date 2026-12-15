"""Thumb-2 BL/BLX callers of given targets in eg.bin (file offset = addr - 0x10020000)."""
import struct, sys, bisect, csv
BASE = 0x10020000
d = open(sys.argv[1], 'rb').read()
targets = {int(t, 16) for t in sys.argv[3:]}
funcs = []
for r in csv.DictReader(open(sys.argv[2], encoding='utf-8', errors='replace')):
    try: funcs.append((int(r['addr'], 16), r['name'], r['module']))
    except ValueError: pass
funcs.sort(); starts = [f[0] for f in funcs]
def owner(a):
    i = bisect.bisect_right(starts, a) - 1
    return funcs[i] if i >= 0 else None
for o in range(0, len(d) - 4, 2):
    h1, h2 = struct.unpack_from('<HH', d, o)
    if (h1 & 0xf800) != 0xf000 or (h2 & 0xc000) != 0xc000: continue
    s = (h1 >> 10) & 1; j1 = (h2 >> 13) & 1; j2 = (h2 >> 11) & 1
    i1 = 1 - (j1 ^ s); i2 = 1 - (j2 ^ s)
    off = (s << 24) | (i1 << 23) | (i2 << 22) | ((h1 & 0x3ff) << 12) | ((h2 & 0x7ff) << 1)
    if s: off -= 1 << 25
    pc = BASE + o + 4
    tgt = pc + off
    if not (h2 & 0x1000): tgt &= ~3  # BLX to ARM
    if tgt in targets:
        f = owner(BASE + o)
        print(f'{BASE+o:#x} -> {tgt:#x}  in {f[1]} ({f[2]})' if f else f'{BASE+o:#x} -> {tgt:#x}')
