#!/usr/bin/env python3
# Find xrefs (literal pool pointers) to USB30 debug strings and dump referencing code context.
import struct

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000

targets = [0x11B77958, 0x11B77EA2, 0x11B77EDF, 0x11B77F59,
           0x11BFD788, 0x11BFD9EC, 0x11BFDCD2, 0x11BFDD0F, 0x11BFDD89]
data = open(EG, "rb").read()
n = len(data)

def find_aligned(val):
    res = []
    tgt = struct.pack("<I", val)
    off = 0
    while True:
        i = data.find(tgt, off)
        if i < 0: break
        if i % 4 == 0:
            res.append(BASE + i)
        off = i + 1
    return res

for t in targets:
    refs = find_aligned(t)
    print(f"string 0x{t:08X}: refs {['0x%x'%r for r in refs]}")

# dump context (code) around each ref site: 16 words before, 16 after
def dump_ctx(va, before=8, after=8):
    off = va - BASE
    lo = max(0, off - 4*before); hi = min(n, off + 4*after + 4)
    print(f"--- context @ 0x{va:08X} ---")
    for j in range(lo, hi, 4):
        v = struct.unpack_from("<I", data, j)[0]
        mark = " <<<" if BASE + j == va else ""
        print(f"  0x{BASE+j:08X}: 0x{v:08X}{mark}")

for t in targets:
    for r in find_aligned(t):
        dump_ctx(r)
        print()
