"""List all BL/B targets from a code range."""
import struct, sys
from pathlib import Path
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE = 0x10020000
lo, hi = (int(x, 16) for x in sys.argv[1:3])
hw = struct.unpack_from(f'<{len(src) // 2}H', src, 0)
for i in range(lo - BASE >> 1, min(hi - BASE >> 1, len(hw) - 1)):
    a, b = hw[i], hw[i + 1]
    if (a & 0xF800) != 0xF000 or (b & 0xD000) not in (0xD000, 0xC000):
        continue
    s = (a >> 10) & 1
    j1, j2 = (b >> 13) & 1, (b >> 11) & 1
    off = (s << 24) | ((1 - (j1 ^ s)) << 23) | ((1 - (j2 ^ s)) << 22) | ((a & 0x3FF) << 12) | ((b & 0x7FF) << 1)
    off -= s << 25
    site = BASE + 2 * i
    t = site + 4 + off
    if (b & 0xD000) == 0xC000:
        t &= ~3
    print(f'{site:#x} -> {t:#x}')
