#!/usr/bin/env python3
# Thumb-2 disassembly helper for EG firmware regions (capstone).
import struct, sys
from capstone import *
from capstone.arm import *

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
data = open(EG, "rb").read()

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
md.detail = True

def disas(va, size=0x100):
    off = va - BASE
    code = data[off:off+size]
    for i in md.disasm(code, va):
        line = f"0x{i.address:08x}:  {i.mnemonic:8s} {i.op_str}"
        # annotate literal pool loads (ldr rX, [pc, #imm])
        if i.mnemonic == 'ldr' and '[pc' in i.op_str:
            try:
                # compute target
                imm = int(i.op_str.split('#')[1].rstrip(']'), 0)
                tgt = (i.address + 4) & ~3
                tgt += imm
                val = struct.unpack_from('<I', data, tgt - BASE)[0]
                line += f"    ; [0x{tgt:08x}] = 0x{val:08x}"
            except Exception:
                pass
        print(line)

if __name__ == "__main__":
    va = int(sys.argv[1], 16)
    size = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x100
    disas(va, size)
