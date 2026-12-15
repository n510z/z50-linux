#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""MXIC/GPV sweep: ищем в EG (base 0x10020000) и HWBOOT-4 (base 0x10000000)
все ссылки на диапазоны 0x28100000-0x28FFFFFF и 0x29000000-0x29FFFFFF
(за пределами уже проверенного 0x28000000-0x280FFFFF), а также
movw/movt-пары (метод cqkking) и TREGION-паттерн (старт-адрес/размер)."""
import struct, sys

def thumb_movw_imm(w1, w2):
    # MOVW: 11110 i 10 0100 imm4 | 0 imm3 Rd imm8
    if (w1 & 0xFBF0) != 0xF240: return None
    imm4 = w1 & 0xF
    i = (w1 >> 10) & 1
    imm3 = (w2 >> 12) & 0x7
    imm8 = w2 & 0xFF
    return (imm4 << 12) | (i << 11) | (imm3 << 8) | imm8

def thumb_movt_imm(w1, w2):
    # MOVT: 11110 i 10 1100 imm4 | 0 imm3 Rd imm8
    if (w1 & 0xFBF0) != 0xF2C0: return None
    imm4 = w1 & 0xF
    i = (w1 >> 10) & 1
    imm3 = (w2 >> 12) & 0x7
    imm8 = w2 & 0xFF
    return (imm4 << 12) | (i << 11) | (imm3 << 8) | imm8

def thumb_movw_imm_a32(w):
    # ARM MOVW: cond 0011 0000 imm4 Rd imm12
    if (w & 0x0FF00000) != 0x03000000: return None
    imm4 = (w >> 16) & 0xF
    imm12 = w & 0xFFF
    return (imm4 << 12) | imm12

def thumb_movt_imm_a32(w):
    if (w & 0x0FF00000) != 0x03400000: return None
    imm4 = (w >> 16) & 0xF
    imm12 = w & 0xFFF
    return (imm4 << 12) | imm12

def run(path, base, name):
    data = open(path, 'rb').read()
    n = len(data) // 4
    print(f"=== {name}: {path} base 0x{base:08X} size 0x{len(data):X} ===")
    hits = {}
    # 1) literal/data words in ranges
    ranges = [(0x28100000, 0x28FFFFFF), (0x29000000, 0x29FFFFFF)]
    for i in range(n):
        w = struct.unpack_from('<I', data, i*4)[0]
        for lo, hi in ranges:
            if lo <= w <= hi:
                hits.setdefault(w, []).append(base + i*4)
    if not hits:
        print("  literal/data words: NONE")
    else:
        print(f"  literal/data words: {len(hits)} уникальных значений")
        for w in sorted(hits):
            locs = hits[w][:6]
            print(f"    0x{w:08X}  x{len(hits[w])}  @ " + " ".join(f"0x{a:08X}" for a in locs))
    # 2) movw/movt Thumb pairs
    pair_hits = []
    for i in range(n-1):
        w1, w2 = struct.unpack_from('<II', data, i*4)
        lo = thumb_movw_imm(w1, w2)
        if lo is None: continue
        # movt within next 16 instructions
        for j in range(i+1, min(i+17, n-1)):
            a1, a2 = struct.unpack_from('<II', data, j*4)
            hi = thumb_movt_imm(a1, a2)
            if hi is None: continue
            addr = (hi << 16) | lo
            if 0x28100000 <= addr <= 0x28FFFFFF or 0x29000000 <= addr <= 0x29FFFFFF:
                pair_hits.append((base + i*4, addr))
    print(f"  Thumb movw/movt пары: {len(pair_hits)}")
    for va, addr in pair_hits[:20]:
        print(f"    @0x{va:08X} -> 0x{addr:08X}")
    # 3) ARM movw/movt
    arm_hits = []
    for i in range(n-1):
        w1, w2 = struct.unpack_from('<II', data, i*4)
        lo = thumb_movw_imm_a32(w1)
        if lo is None: continue
        hi = thumb_movt_imm_a32(w2)
        if hi is None: continue
        addr = (hi << 16) | lo
        if 0x28100000 <= addr <= 0x28FFFFFF or 0x29000000 <= addr <= 0x29FFFFFF:
            arm_hits.append((base + i*4, addr))
    print(f"  ARM movw/movt: {len(arm_hits)}")
    for va, addr in arm_hits[:20]:
        print(f"    @0x{va:08X} -> 0x{addr:08X}")
    # 4) TREGION-паттерн: слова 0x40000000/0x60000000/0xA0000000 с соседями-размерами 0x20000000/0x40000000
    tp = []
    for i in range(n-3):
        w = struct.unpack_from('<I', data, i*4)[0]
        if w in (0x40000000, 0x60000000, 0xA0000000):
            w1 = struct.unpack_from('<I', data, i*4+4)[0]
            w2 = struct.unpack_from('<I', data, i*4+8)[0]
            if w1 in (0x20000000, 0x40000000) or w2 in (0x20000000, 0x40000000):
                tp.append((base + i*4, w, w1, w2))
    print(f"  TREGION-подобные паттерны (старт+размер): {len(tp)}")
    for va, w, w1, w2 in tp[:12]:
        print(f"    @0x{va:08X}: {w:08X} {w1:08X} {w2:08X}")

run(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi", 0x10020000, "EG C2.60")
run(r"Z:/proshivka/mv10/evidence/camera/HWBOOT-4-2026-11-14.BIN", 0x10000000, "HWBOOT-4")
