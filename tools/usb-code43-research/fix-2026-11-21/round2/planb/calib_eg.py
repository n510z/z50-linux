#!/usr/bin/env python3
# Calibrate: how do known DWC3 MMIO literals appear in EG? (LE vs BE, near literals)
import struct

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000

known = [0x2AA0C400, 0x2AA0C800, 0x2AA0C000, 0x2AA10000, 0x2AA11000, 0x2AA00000]

data = open(EG, "rb").read()
n = len(data)

for kv in known:
    # little-endian at 4-byte aligned
    les = []
    bes = []
    target_le = struct.pack("<I", kv)
    target_be = struct.pack(">I", kv)
    off = 0
    while True:
        i = data.find(target_le, off)
        if i < 0: break
        if i % 4 == 0:
            les.append(BASE + i)
        off = i + 1
    off = 0
    while True:
        i = data.find(target_be, off)
        if i < 0: break
        if i % 4 == 0:
            bes.append(BASE + i)
        off = i + 1
    print(f"0x{kv:08X}: LE aligned x{len(les)} {['0x%x'%v for v in les[:12]]}")
    print(f"          BE aligned x{len(bes)} {['0x%x'%v for v in bes[:12]]}")

# also dump +-32 bytes around first LE hit of 0x2AA0C400 to see literal pool pattern
target_le = struct.pack("<I", 0x2AA0C400)
i = data.find(target_le)
while i >= 0 and i % 4:
    i = data.find(target_le, i+1)
if i >= 0:
    lo = max(0, i-32); hi = min(n, i+40)
    print("\ncontext around first aligned 0x2AA0C400 LE @VA 0x%x:" % (BASE+i))
    for j in range(lo, hi, 4):
        v = struct.unpack_from("<I", data, j)[0]
        mark = " <<<" if j == i else ""
        print(f"  VA 0x{BASE+j:08X}: 0x{v:08X}{mark}")
