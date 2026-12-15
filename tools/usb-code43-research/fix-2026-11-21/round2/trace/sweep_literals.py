#!/usr/bin/env python
# Sweep literal pools + MOVW/MOVT pairs for 0x0426xxxx / 0x0428xxxx / USB-range constants
# Read-only. Output -> sweep_literals_report.txt
import sys, struct

EG  = r"C:/z50tmp/eg1630_026000.bi"
HWB = r"C:/z50tmp/HWBOOT-4-2026-11-14.BIN"
EX  = r"C:/z50tmp/ex1630_021000.bi"

TARGETS = [
    (0x0426A000, 0x0426AFFF, "0x0426Axxx [STATUS 0x0426A000 PAGE - PRIORITY]"),
    (0x04266000, 0x04266FFF, "0x04266xxx"),
    (0x04268000, 0x04268FFF, "0x04268xxx"),
    (0x04264000, 0x04264FFF, "0x04264xxx (PLL/prelog)"),
    (0x04260000, 0x0426FFFF, "0x0426xxxx (other)"),
    (0x04280000, 0x0428FFFF, "0x0428xxxx (clk/pwr banks)"),
    (0x2AA00000, 0x2AAFFFFF, "0x2AAxxxxx (USB)"),
    (0x2B000000, 0x2B0FFFFF, "0x2B0xxxxx (USB bridge/resets)"),
    (0x2C0A0000, 0x2C0AFFFF, "0x2C0A0000 (SIO to MCU)"),
    (0x1D000000, 0x1D0FFFFF, "0x1D0xxxxx (GR-III-style CLKSTOP)"),
    (0x1B100000, 0x1B1FFFFF, "0x1B1xxxxx (GR-III-style EXS/RAM_PD)"),
    (0x19000000, 0x1900FFFF, "0x1900xxxx (GPV/RIb?)"),
    (0x28000000, 0x2800FFFF, "0x2800xxxx"),
    (0x04008000, 0x0400FFFF, "0x04008xxx (boot SRAM)"),
]

def classify(v):
    for lo, hi, name in TARGETS:
        if lo <= v <= hi:
            return name
    return None

IMAGES = [
    ("EG",   EG,  0x10020000),
    ("HWBOOT", HWB, 0x10000000),
    ("EXMCU", EX, 0x08000000),
]
# ARM926 image sits inside EG at VA 0x119EC030-0x11C32EF0
A926_LO, A926_HI = 0x119EC030, 0x11C32EF0

out = open(r"Z:/proshivka/mv10/tmp/usb43-fix-2026-11-21/round2/trace/sweep_literals_report.txt", "w", encoding="utf-8")
def W(s):
    print(s); out.write(s + "\n")

for name, path, base in IMAGES:
    data = open(path, "rb").read()
    W("=" * 90)
    W("IMAGE %s  len=0x%x  VA 0x%08X-0x%08X" % (name, len(data), base, base + len(data) - 1))
    W("=" * 90)
    hits = {}
    # 1) aligned 32-bit words (literal pools / data tables)
    for off in range(0, len(data) - 3, 4):
        v = int.from_bytes(data[off:off+4], "little")
        c = classify(v)
        if c:
            hits.setdefault(c, []).append((base + off, v))
    # 2) unaligned (packed literals are rare but check odd words only for ARM926 region later)
    # 3) Thumb-2 MOVW/MOVT decode over every halfword-aligned position
    mvw = {}   # va -> (imm16, rd)  recent MOVW
    for off in range(0, len(data) - 3, 2):
        hw1 = int.from_bytes(data[off:off+2], "little")
        op = hw1 & 0xFBF0
        if op not in (0xF240, 0xF2C0):
            continue
        hw2 = int.from_bytes(data[off+2:off+4], "little")
        i  = (hw1 >> 10) & 1
        imm4 = hw1 & 0xF
        imm3 = (hw2 >> 12) & 0x7
        rd = (hw2 >> 8) & 0xF
        imm8 = hw2 & 0xFF
        if (hw2 >> 15) != 0:
            continue
        imm16 = (imm4 << 12) | (i << 11) | (imm3 << 8) | imm8
        va = base + off
        if op == 0xF240:
            mvw[rd] = (va, imm16)
        else:  # MOVT: combine with a MOVW for same rd seen within 40 bytes back
            prev = mvw.get(rd)
            if prev and 0 < va - prev[0] <= 40:
                val = (imm16 << 16) | prev[1]
                c = classify(val)
                if c:
                    hits.setdefault(c, []).append((va, "MOVW@0x%X+MOVT=0x%08X (rd r%d)" % (prev[0], val, rd)))
    # 4) A32 MOVW/MOVT (ARM code: EG boot prelog/HWBOOT)
    for off in range(0, len(data) - 3, 4):
        w = int.from_bytes(data[off:off+4], "little")
        top = w & 0x0FF00000
        if top in (0x03000000, 0x03400000):
            imm4 = (w >> 16) & 0xF
            rd = (w >> 12) & 0xF
            imm12 = w & 0xFFF
            imm16 = (imm4 << 12) | imm12
            va = base + off
            kind = "MOVW" if top == 0x03000000 else "MOVT"
            c = classify(imm16 << (16 if kind == "MOVT" else 0))
            if c and kind == "MOVT":
                hits.setdefault(c, []).append((va, "A32 MOVT imm16=0x%04X rd r%d (need pair)" % (imm16, rd)))
    # 5) A32 MOV/MVN immediate for small masks (bit4=0x10 etc. not needed)
    for c, lst in hits.items():
        if not lst:
            continue
        # dedupe
        seen = set(); rows = []
        for va, v in lst:
            key = (va, str(v))
            if key in seen: continue
            seen.add(key); rows.append((va, v))
        rows.sort()
        W("")
        W("--- %s : %d hits ---" % (c, len(rows)))
        for va, v in rows:
            tag = ""
            if name == "EG" and A926_LO <= va <= A926_HI:
                tag = "  [ARM926 image region]"
            W("  VA 0x%08X: %s%s" % (va, v if isinstance(v, str) else "0x%08X" % v, tag))
W("")
W("END")
out.close()
