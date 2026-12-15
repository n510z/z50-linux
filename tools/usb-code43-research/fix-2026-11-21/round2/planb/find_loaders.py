#!/usr/bin/env python3
# Find all Thumb-2 LDR-literal loads targeting given pool words, across whole EG.
import struct, sys
from capstone import *

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
data = open(EG, "rb").read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
md.detail = True

targets = {int(t, 16) for t in sys.argv[1:]}
print("searching loads of pools:", [f"0x{t:08x}" for t in sorted(targets)])

# scan every 2-byte offset as potential Thumb instruction
n = len(data)
found = []
for off in range(0, n - 3, 2):
    hw1 = struct.unpack_from("<H", data, off)[0]
    va = BASE + off
    # cheap filter: only look at instruction boundaries heuristically - try disassembling
    # any halfword pair that could be ldr literal (T1: 01001 Rd iiiiiiiii / T2: F8DF 0000)
    if (hw1 & 0xF800) == 0x4800:  # T1 ldr literal
        imm = (hw1 & 0xFF) * 4
        tgt = ((va + 4) & ~3) + imm
        if tgt in targets:
            found.append((va, f"ldr literal T1 -> 0x{tgt:08x}"))
    elif hw1 == 0xF8DF:  # T2 ldr.w literal
        hw2 = struct.unpack_from("<H", data, off + 2)[0]
        # T2 encoding: F8DF 0000 with U bit 7, imm12
        imm12 = hw2 & 0xFFF
        up = (hw2 >> 7) & 1
        if up:
            tgt = ((va + 4) & ~3) + imm12
            if tgt in targets:
                found.append((va, f"ldr.w literal T2 -> 0x{tgt:08x}"))
        else:
            tgt = ((va + 4) & ~3) - imm12
            if tgt in targets:
                found.append((va, f"ldr.w literal T2(neg) -> 0x{tgt:08x}"))

for va, what in found:
    print(f"0x{va:08X}: {what}")
print(f"total {len(found)}")
