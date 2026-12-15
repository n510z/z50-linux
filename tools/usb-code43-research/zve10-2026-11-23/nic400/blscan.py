"""BL/B.W scan for arbitrary targets across FULL WI image. Usage: python blscan.py target1 [target2...]"""
import struct, sys
from pathlib import Path
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE = 0x10020000
targets = {int(x, 16): [] for x in sys.argv[1:]}
hw = struct.unpack_from(f'<{len(src) // 2}H', src, 0)
for i in range(len(hw) - 1):
    a, b = hw[i], hw[i + 1]
    if (a & 0xF800) != 0xF000:
        continue
    kind = b & 0xD000
    if kind not in (0xD000, 0xC000, 0x9000):
        continue
    s = (a >> 10) & 1
    imm10 = a & 0x3FF
    j1 = (b >> 13) & 1; j2 = (b >> 11) & 1
    i1 = 1 - (j1 ^ s); i2 = 1 - (j2 ^ s)
    imm11 = b & 0x7FF
    off = (s << 24) | (i1 << 23) | (i2 << 22) | (imm10 << 12) | (imm11 << 1)
    if s:
        off -= 1 << 25
    pc = BASE + 2 * i + 4
    t = pc + off
    if kind == 0xC000:
        t &= ~3
    if t in targets:
        targets[t].append(hex(pc))
for t, sites in targets.items():
    print(hex(t), 'refs:', len(sites), sites[:80])
