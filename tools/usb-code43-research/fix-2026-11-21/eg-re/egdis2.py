"""Disassemble EG1630 regions (VA = file offset + 0x10020000). Read-only tool.
Usage: python -I egdis2.py <va_hex> <n> [t|a]   (t=thumb default, a=arm)
       python -I egdis2.py <va_hex> <n> t  -  prints until bx/pop or n insns
"""
import sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
eg = EG.read_bytes()

def dis(va, n=60, thumb=True, stop_on_ret=False):
    off = va - BASE
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
    md.skipdata = True
    out = []
    for ins in md.disasm(eg[off:off + n * 6 + 32], va):
        out.append(f"{ins.address:08x}  {ins.bytes.hex():<12} {ins.mnemonic} {ins.op_str}")
        if len(out) >= n:
            break
        if stop_on_ret and (ins.mnemonic in ("bx", "pop", "b.w") and "{" in ins.op_str or ins.mnemonic == "pop"):
            break
    return "\n".join(out)

def word(va):
    import struct
    off = va - BASE
    return struct.unpack_from("<I", eg, off)[0]

if __name__ == "__main__":
    va = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    mode = sys.argv[3] if len(sys.argv) > 3 else "t"
    print(dis(va, n, thumb=(mode == "t")))
