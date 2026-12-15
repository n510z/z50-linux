"""Scan whole image for raw dwords in [lo,hi] (RAM pointers). Usage: ramscan.py lo hi"""
import struct, sys
from pathlib import Path
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE = 0x10020000
lo, hi = (int(x, 16) for x in sys.argv[1:3])
hits = []
for o in range(0, len(src) - 4, 4):
    v = struct.unpack_from('<I', src, o)[0]
    if lo <= v <= hi:
        hits.append((BASE + o, v))
for a, v in hits:
    print(f'{a:#x} -> {v:#x}')
print('total', len(hits))
