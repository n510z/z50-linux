#!/usr/bin/env python
# Combined: (1) literal VALUE scan with xrefs for a set of target values inside EG code region
# (2) BL/BLX branch xrefs to a given VA (Thumb T1/T2 + A32)
# usage: python -I xrefs2.py bl <target_va>
#        python -I xrefs2.py lit 04266008 [maxhits]
import sys

path = r"C:/z50tmp/eg1630_026000.bi"
base = 0x10020000
data = open(path, "rb").read()
n = len(data)

mode = sys.argv[1]
target = int(sys.argv[2], 16)

def report(va, kind, tgt, extra=""):
    print("0x%08X: %-18s -> 0x%08X %s" % (va, kind, tgt, extra))

if mode == "bl":
    # Thumb BL: hw1 = 11110 S imm10, hw2 = 11 J1 1 J2 imm11
    for off in range(0, n - 4, 2):
        hw1 = int.from_bytes(data[off:off+2], "little")
        if (hw1 & 0xF800) != 0xF000:
            continue
        hw2 = int.from_bytes(data[off+2:off+4], "little")
        if (hw2 & 0xD000) != 0xD000:
            continue
        S = (hw1 >> 10) & 1
        imm10 = hw1 & 0x3FF
        J1 = (hw2 >> 13) & 1
        J2 = (hw2 >> 11) & 1
        imm11 = hw2 & 0x7FF
        I1 = ~(J1 ^ S) & 1
        I2 = ~(J2 ^ S) & 1
        imm32 = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1)
        if S:
            imm32 |= 0xFE000000
            imm32 -= 1 << 32
        tgt = base + off + 4 + imm32
        link = (hw2 & 0x4000) != 0  # bit12 = 1 → BL
        if link and tgt == target:
            report(base + off, "Thumb BL", tgt)
        # BLX (arm target, H=0): hw2 = 11 J1 0 J2 imm11 H
        if (hw2 & 0xD800) == 0xC800 and not link:
            if tgt & 3 == 0 and tgt == target:
                report(base + off, "Thumb BLX", tgt)
    # A32 BL: cond 1011 imm24 ; BLX: 1111 1011 imm24
    for off in range(0, n - 4, 4):
        w = int.from_bytes(data[off:off+4], "little")
        if (w & 0x0F000000) == 0x0B000000:
            imm24 = w & 0xFFFFFF
            if imm24 & 0x800000:
                imm24 -= 0x1000000
            tgt = base + off + 8 + (imm24 << 2)
            if tgt == target:
                report(base + off, "A32 BL", tgt)
        if (w & 0xFF000000) == 0xFA000000:
            imm24 = w & 0xFFFFFF
            if imm24 & 0x800000:
                imm24 -= 0x1000000
            tgt = base + off + 8 + (imm24 << 2) + ((w & 0x1000000) >> 23) * 2
            if tgt == target:
                report(base + off, "A32 BLX", tgt)
elif mode == "lit":
    maxhits = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    # scan for literal slots containing the value, then find loaders
    slots = []
    for off in range(0, n - 4, 4):
        if int.from_bytes(data[off:off+4], "little") == target:
            slots.append(base + off)
    print("slots with value 0x%08X: %s" % (target, ["0x%X" % s for s in slots]))
    for slot in slots:
        print("--- xrefs to slot 0x%08X ---" % slot)
        lo = hi = slot
        for off in range(0, n - 4, 2):
            va = base + off
            hw = int.from_bytes(data[off:off+2], "little")
            if (hw & 0xF800) == 0x4800:
                imm8 = hw & 0xFF
                t = ((va + 4) & ~3) + imm8 * 4
                if t == slot:
                    report(va, "T1 ldr", t)
            if (hw & 0xFFFF) == 0xF8DF and off + 4 <= n:
                hw2 = int.from_bytes(data[off+2:off+4], "little")
                t = ((va + 4) & ~3) + (hw2 & 0xFFF)
                if t == slot:
                    report(va, "T2 ldr.w", t)
            if (hw & 0xFFFF) == 0xF85F and off + 4 <= n:
                hw2 = int.from_bytes(data[off+2:off+4], "little")
                t = ((va + 4) & ~3) - (hw2 & 0xFFF)
                if t == slot:
                    report(va, "T2 ldr.w-", t)
            if off % 4 == 0 and off + 4 <= n:
                w = int.from_bytes(data[off:off+4], "little")
                for m, v, lbl in ((0x0F7F0000, 0x051F0000, "A32 ldr"), (0x0F7F0000, 0x055F0000, "A32 ldrb")):
                    if (w & m) == v:
                        U = (w >> 23) & 1
                        imm12 = w & 0xFFF
                        pc = va + 8
                        t = pc + imm12 if U else pc - imm12
                        if t == slot:
                            report(va, lbl, t)
