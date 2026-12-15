"""Scan image for 32-bit words equal to given values (or value|1). Also report file offsets -> VA."""
import struct, sys
from pathlib import Path
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE, END = 0x10020000, len(src)
vals = {int(x, 16) for x in sys.argv[1:]}
want = set()
for v in vals:
    want.add(v); want.add(v | 1)
n = 0
for o in range(0, len(src) - 4, 4):
    w = struct.unpack_from('<I', src, o)[0]
    if w in want:
        print(f'VA {BASE + o:#x} = {w:#x}')
        n += 1
print('total', n)
