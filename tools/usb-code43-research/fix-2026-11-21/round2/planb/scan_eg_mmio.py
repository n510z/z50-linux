#!/usr/bin/env python3
# Scan EG firmware binary for 32-bit literals matching MMIO ranges of interest.
# Read-only analysis. python -I usage intended.
import struct, sys, collections

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000  # VA of file offset 0 (per task)

RANGES = [
    ("A_UDC_m9m_hi",  0x2AA40000, 0x2AAFFFFF),
    ("B_0x2AB",       0x2AB00000, 0x2ABFFFFF),
    ("C_2B00_usb2",   0x2B000000, 0x2B0FFFFF),
    ("D_2B10",        0x2B100000, 0x2B1FFFFF),
    ("E_m10v_1b0x",   0x1B000000, 0x1B1FFFFF),
    ("F_gp1_gp1_19",  0x19000000, 0x190FFFFF),
    ("G_19A_19C",     0x19A00000, 0x19CFFFFF),
    ("H_0x2AA_all",   0x2AA00000, 0x2AA3FFFF),
]

def main():
    data = open(EG, "rb").read()
    print(f"EG size: {len(data)} bytes (0x{len(data):x})")
    hits = collections.defaultdict(list)
    n = len(data)
    for off in range(0, n - 3, 4):
        v = struct.unpack_from("<I", data, off)[0]
        for name, lo, hi in RANGES:
            if lo <= v <= hi:
                va = BASE + off
                hits[name].append((va, v))
                break
    for name in sorted(hits):
        lst = hits[name]
        print(f"\n== {name}: {len(lst)} hits ==")
        # unique values with count
        cnt = collections.Counter(v for _, v in lst)
        for v, c in cnt.most_common(60):
            # sample VAs
            samples = [f"0x{va:08x}" for va, vv in lst if vv == v][:5]
            print(f"  0x{v:08X} x{c}  @ {','.join(samples)}")

if __name__ == "__main__":
    main()
