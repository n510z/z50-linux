# SPDX-License-Identifier: GPL-3.0-or-later
"""Scan EG image: (1) all 4-byte literals 0x04281058/0x0428105C/0x04280078-region and 0x2AAx/0x2Bx
addresses with context; (2) literal profile of module ranges. python -I lit_scan.py"""
import struct
from pathlib import Path

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
eg = EG.read_bytes()
n = len(eg) // 4

def find_words(*vals):
    out = []
    for i in range(n):
        v = struct.unpack_from('<I', eg, i * 4)[0]
        if v in vals:
            out.append((BASE + i * 4, v))
    return out

print('=== literals 0x04281058 / 0x0428105C in image ===')
for a, v in find_words(0x04281058, 0x0428105C):
    ctx = eg[a - BASE - 8:a - BASE + 24].hex()
    print('%08x = %08x  ctx: %s' % (a, v, ctx))

print()
print('=== literal profile 0x10370000-0x10378000 (usb3b?) ===')
lo, hi = 0x10370000 - BASE, 0x10378000 - BASE
hits = {}
for i in range(lo // 4, hi // 4):
    v = struct.unpack_from('<I', eg, i * 4)[0]
    if 0x2AA00000 <= v < 0x2AA40000 or 0x2B000000 <= v < 0x2B300000 or 0x04280000 <= v < 0x04290000 or 0x2A100000 <= v < 0x2A110000:
        print('%08x: %08x' % (BASE + i * 4, v))
