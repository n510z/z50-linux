"""Scan EG code for BL/BLX instructions targeting a list of functions.
Thumb BL (F0..F7 | D8..FF second half prefix 11x1) and ARM BL/BLX. Read-only.
"""
import struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
LIMIT = 0x600000
eg = EG.read_bytes()[:LIMIT]

TARGETS = [
    0x100202b8, 0x100202bc, 0x100202f4, 0x10020394, 0x10020814, 0x100208d4,
    0x1002bd9c, 0x1002c300, 0x1002c340, 0x1002c384, 0x1002d700, 0x1002d840,
    0x100235d0, 0x10023cc4, 0x100539bc, 0x1005392e, 0x100538d0, 0x100539ce,
    0x10053884, 0x101d92c0, 0x101d95a6, 0x101d91d6, 0x101d91d8, 0x101d9616,
    0x101d961c, 0x10206780, 0x10206782, 0x1020681a, 0x10206826,
    0x103303c2, 0x10331470, 0x1033063e, 0x10331b42,
    0x10368e8a, 0x1036941e, 0x103693f6, 0x103693fa,
    0x105285be, 0x1052890c, 0x100da658, 0x100da6e8, 0x100da732,
    0x101ab994, 0x102666aa, 0x10269270, 0x1017306c,
]
TSET = set(TARGETS)

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.skipdata = True
found = {t: [] for t in TARGETS}
for ins in md.disasm_lite(eg, BASE):
    addr, size, mnem, op = ins
    if mnem in ("bl", "blx") and op.startswith("#"):
        try:
            t = int(op[1:], 16)
        except ValueError:
            continue
        if t in TSET:
            found[t].append((addr, mnem))
arm = Cs(CS_ARCH_ARM, CS_MODE_ARM)
arm.skipdata = True
for ins in arm.disasm_lite(eg[:0x10000], BASE):
    addr, size, mnem, op = ins
    if mnem in ("bl", "blx") and op.startswith("#"):
        try:
            t = int(op[1:], 16)
        except ValueError:
            continue
        if t in TSET:
            found[t].append((addr, mnem + "-arm"))

for t in TARGETS:
    callers = found[t]
    print(f"{t:08x}: {len(callers)} callers: " + ", ".join(f"{a:08x}({m})" for a, m in callers[:12]))
