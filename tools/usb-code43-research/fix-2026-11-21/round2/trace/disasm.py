#!/usr/bin/env python
# Disassemble a range from EG/HWBOOT/EX images with literal-pool annotation.
# usage: python -I disasm.py <eg|hwboot|ex> <va_hex> <count_instr> [arm|thumb]
import sys
from capstone import *
from capstone.arm import *

EG  = (r"C:/z50tmp/eg1630_026000.bi", 0x10020000)
HWB = (r"C:/z50tmp/HWBOOT-4-2026-11-14.BIN", 0x10000000)
EX  = (r"C:/z50tmp/ex1630_021000.bi", 0x08000000)
IMG = {"eg": EG, "hwboot": HWB, "ex": EX}

name, va_s, cnt, mode = sys.argv[1], sys.argv[2], int(sys.argv[3]), (sys.argv[4] if len(sys.argv) > 4 else "thumb")
path, base = IMG[name]
data = open(path, "rb").read()
va = int(va_s, 16)
off = va - base
end = min(len(data), off + cnt * 6)
code = data[off:end]

md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
md.detail = True
if mode == "thumb":
    md.mode = CS_MODE_THUMB
md.skipdata = True

# collect literals for annotation: scan +-0x400 around for 32-bit words that look like addresses
lits = {}
for o in range(max(0, off - 0x200), min(len(data) - 4, off + cnt * 4 + 0x200), 4):
    v = int.from_bytes(data[o:o+4], "little")
    if 0x04000000 <= v <= 0x2FFFFFFF or 0x10000000 <= v <= 0x11E00000 or 0xC0000000 <= v <= 0xC4000000 or 0x08000000 <= v <= 0x08080000:
        lits[base + o] = v

n = 0
for ins in md.disasm(code, va):
    n += 1
    if n > cnt: break
    line = "0x%08X: %-10s %s" % (ins.address, ins.mnemonic, ins.op_str)
    # annotate pc-relative loads
    for op in ins.operands:
        if op.type == ARM_OP_MEM and ins.reg_name(op.mem.base) == "pc":
            pc = (ins.address + 4) & ~3
            t = pc + op.mem.disp * 4 if md.mode == CS_MODE_ARM else pc + op.mem.disp
            # thumb: pc = addr+4 aligned
            if t in lits:
                line += "   ; [0x%X] = 0x%08X" % (t, lits[t])
    print(line)
    if n >= cnt: break
