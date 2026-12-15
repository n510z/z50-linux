#!/usr/bin/env python
# Find all literal-load xrefs to a VA (or range) in an image. ARM(A32) + Thumb(T1/T2) LDR-literal.
# usage: python -I xref_literal.py <eg|hwboot|ex> <lo_va_hex> [hi_va_hex] [scan_lo] [scan_hi]
import sys

EG  = (r"C:/z50tmp/eg1630_026000.bi", 0x10020000)
HWB = (r"C:/z50tmp/HWBOOT-4-2026-11-14.BIN", 0x10000000)
EX  = (r"C:/z50tmp/ex1630_021000.bi", 0x08000000)
IMG = {"eg": EG, "hwboot": HWB, "ex": EX}

name = sys.argv[1]
lo = int(sys.argv[2], 16)
hi = int(sys.argv[3], 16) if len(sys.argv) > 3 and sys.argv[3].lower() != "same" else lo
slo = int(sys.argv[4], 16) if len(sys.argv) > 4 else None
shi = int(sys.argv[5], 16) if len(sys.argv) > 5 else None
path, base = IMG[name]
data = open(path, "rb").read()
n = len(data)
if slo is None:
    slo = base
if shi is None:
    shi = base + n - 4
slo -= base; shi -= base

res = []
for off in range(max(0, slo & ~1), min(n - 4, shi), 2):
    va = base + off
    # T1 ldr literal: 01001 Rt imm8
    hw = int.from_bytes(data[off:off+2], "little")
    if (hw & 0xF800) == 0x4800:
        imm8 = hw & 0xFF
        tgt = ((va + 4) & ~3) + imm8 * 4
        if lo <= tgt <= hi:
            res.append((va, "T1 ldr pc-rel", tgt))
    # T2 ldr.w literal: F8DF (U=1) / F8DF with U bit in hw2
    if (hw & 0xFFFF) == 0xF8DF and off + 4 <= n:
        hw2 = int.from_bytes(data[off+2:off+4], "little")
        U = (hw2 >> 7) & 1 if False else None  # F8DF means add variant only for literal
        imm12 = hw2 & 0xFFF
        tgt = ((va + 4) & ~3) + imm12
        if lo <= tgt <= hi:
            res.append((va, "T2 ldr.w pc-rel", tgt))
    # T2 negative: F85F (sub)
    if (hw & 0xFFFF) == 0xF85F and off + 4 <= n:
        hw2 = int.from_bytes(data[off+2:off+4], "little")
        imm12 = hw2 & 0xFFF
        tgt = ((va + 4) & ~3) - imm12
        if lo <= tgt <= hi:
            res.append((va, "T2 ldr.w pc-rel-", tgt))
    # A32 ldr literal: cond 01 0 P U B W L | Rn=1111 | Rd | imm12
    # P=1 (imm index): mask 0x0F7F0000, value 0x051F0000 (LDR) / 0x055F0000 (LDRB)
    # P=0,W=1 (post): value 0x041F0000 / 0x045F0000
    if off % 4 == 0 and off + 4 <= n:
        w = int.from_bytes(data[off:off+4], "little")
        for mask, val, lbl in (
            (0x0F7F0000, 0x051F0000, "A32 ldr"),
            (0x0F7F0000, 0x055F0000, "A32 ldrb"),
            (0x0F7F0000, 0x041F0000, "A32 ldrt"),
            (0x0F7F0000, 0x045F0000, "A32 ldrbt"),
        ):
            if (w & mask) == val:
                U = (w >> 23) & 1
                imm12 = w & 0xFFF
                pc = va + 8
                tgt = pc + imm12 if U else pc - imm12
                if lo <= tgt <= hi:
                    res.append((va, lbl, tgt))

res.sort()
for va, kind, tgt in res:
    print("0x%08X: %-16s -> 0x%08X" % (va, kind, tgt))
print("total:", len(res))
