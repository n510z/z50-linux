#!/usr/bin/env python3
# Full scan: aligned 32-bit LE literals in MMIO ranges (noise-filtered)
# + Thumb-2 MOVW/MOVT immediate pairs targeting MMIO high halves.
import struct, collections

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000

data = open(EG, "rb").read()
n = len(data)

# ---------- 1) aligned literal scan ----------
RANGES = [
    (0x2AA00000, 0x2AAFFFFF),
    (0x2AB00000, 0x2ABFFFFF),
    (0x2B000000, 0x2B1FFFFF),
    (0x1B000000, 0x1B1FFFFF),
    (0x19000000, 0x190FFFFF),
    (0x19A00000, 0x19DFFFFF),
]
def inrange(v):
    for lo, hi in RANGES:
        if lo <= v <= hi:
            return True
    return False

lits = collections.defaultdict(list)
for off in range(0, n - 3, 4):
    v = struct.unpack_from("<I", data, off)[0]
    if v & 3:  # word-aligned MMIO only
        continue
    if inrange(v):
        lits[v].append(BASE + off)

print("== aligned 32-bit literals (&3==0) in MMIO ranges ==")
for v in sorted(lits):
    vas = lits[v]
    if len(vas) <= 6:
        print(f"0x{v:08X} x{len(vas)}  @ {','.join('0x%x'%x for x in vas[:6])}")
    else:
        print(f"0x{v:08X} x{len(vas)}  @ first: {','.join('0x%x'%x for x in vas[:4])}")

# ---------- 2) MOVW/MOVT Thumb-2 pairs ----------
def movw_imm(hw):
    # hw1, hw2
    return None

def decode_movw(hw1, hw2):
    # T3 MOVW: 11110 i 1 0 0100 imm4  0 imm3 Rd imm8
    if (hw1 & 0xFBF0) != 0xF240:
        return None
    imm4 = hw1 & 0xF
    i = (hw1 >> 10) & 1
    imm3 = (hw2 >> 12) & 0x7
    rd = (hw2 >> 8) & 0xF
    imm8 = hw2 & 0xFF
    imm16 = (imm4 << 12) | (i << 11) | (imm3 << 8) | imm8
    return rd, imm16

def decode_movt(hw1, hw2):
    # T1 MOVT: 11110 i 0 1100 imm4  0 imm3 Rd imm8
    if (hw1 & 0xFBF0) != 0xF2C0:
        return None
    imm4 = hw1 & 0xF
    i = (hw1 >> 10) & 1
    imm3 = (hw2 >> 12) & 0x7
    rd = (hw2 >> 8) & 0xF
    imm8 = hw2 & 0xFF
    imm16 = (imm4 << 12) | (i << 11) | (imm3 << 8) | imm8
    return rd, imm16

# scan halfwords; collect movt with interesting high immediates
HI = set()
for lo, hi in RANGES:
    for k in range(0x00, 0x10000, 0x1000):
        v = (lo & 0xFFFF0000) | 0
        pass
# simpler: hi candidates for our ranges
hi_set = collections.defaultdict(set)  # hi16 -> set of lo16 seen in movw nearby
movt_hits = []
for off in range(0, n - 3, 2):
    hw1 = struct.unpack_from("<H", data, off)[0]
    d = None
    if (hw1 & 0xFFE0) == 0xF2C0:  # MOVT T1
        hw2 = struct.unpack_from("<H", data, off + 2)[0]
        d = decode_movt(hw1, hw2)
    elif (hw1 & 0xFFE0) == 0xF240:
        hw2 = struct.unpack_from("<H", data, off + 2)[0]
        d = decode_movw(hw1, hw2)
    if d:
        rd, imm = d
        va = BASE + off
        if imm in (0x2AA0, 0x2AA1, 0x2AB0, 0x2B00, 0x1B05, 0x1B04, 0x1B11, 0x1900, 0x19C0):
            movt_hits.append((va, 'MOVT' if (hw1 & 0xFFE0) == 0xF2C0 else 'MOVW', rd, imm))

print("\n== MOVW/MOVT imm 0x2AA0/0x2AA1/0x2AB0/0x2B00/0x1B0x/0x1B11/0x1900/0x19C0 ==")
for va, kind, rd, imm in movt_hits:
    print(f"VA 0x{va:08X}: {kind} r{rd}, 0x{imm:04X}")
print(f"total: {len(movt_hits)}")
