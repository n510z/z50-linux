#!/usr/bin/env python
# Read-only analysis: decode lcd_2014xxxx.bin pages from dump-1 into per-dword lines.
# Usage: python -I parse_lcd_dump.py <dumpdir> <outfile>
import sys, glob, os, struct

dumpdir = sys.argv[1]
outfile = sys.argv[2]

lines = []
for path in sorted(glob.glob(os.path.join(dumpdir, 'lcd_*.bin'))):
    name = os.path.basename(path)
    addr = int(name.replace('lcd_', '').replace('.bin', ''), 16)
    data = open(path, 'rb').read()
    lines.append('=== %s @ 0x%08X len=%d ===' % (name, addr, len(data)))
    if not data:
        lines.append('<empty>')
        continue
    for off in range(0, len(data), 4):
        w = struct.unpack_from('<I', data, off)[0]
        if w != 0:
            lines.append('0x%08X: 0x%08X' % (addr + off, w))
    lines.append('')

with open(outfile, 'w') as f:
    f.write('\n'.join(lines))
print('written', outfile, len(lines), 'lines')
