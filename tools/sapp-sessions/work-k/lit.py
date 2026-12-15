"""Literal words in [lo,hi) in eg.bin with the owning function."""
import struct, sys, bisect, csv
BASE = 0x10020000
d = open('../eg.bin', 'rb').read()
lo, hi = int(sys.argv[1], 16), int(sys.argv[2], 16)
funcs = []
for r in csv.DictReader(open('../INDEX.csv', encoding='utf-8', errors='replace')):
    try: funcs.append((int(r['addr'], 16), int(r['size'] or 0), r['name'], r['module']))
    except ValueError: pass
funcs.sort(); starts = [f[0] for f in funcs]
for o in range(0, len(d) - 3, 4):
    w = struct.unpack_from('<I', d, o)[0]
    if lo <= w < hi:
        i = bisect.bisect_right(starts, BASE + o) - 1
        f = funcs[i] if i >= 0 else (0, 0, '?', '?')
        near = BASE + o < f[0] + f[1] + 0x200
        print(f'{BASE+o:#x}: {w:#010x}  {f[2]} {f[3]}{"" if near else " (far)"}')
