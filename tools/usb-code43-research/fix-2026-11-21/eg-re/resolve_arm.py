"""Resolve ARM pc-relative pools in EG image and annotate STR/LDR pairs.
Usage: python -I resolve_arm.py <va_hex> <n>  -> annotated disasm with pool values.
"""
import sys, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
eg = EG.read_bytes()

def w(va):
    if va - BASE < 0 or va - BASE + 4 > len(eg):
        return None
    return struct.unpack_from("<I", eg, va - BASE)[0]

def run(va, n=80):
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    md.skipdata = True
    off = va - BASE
    # rolling register value model (only ldr-from-pool and mov immediates)
    reg = {}
    for ins in md.disasm(eg[off:off + n * 8 + 64], va):
        line = f"{ins.address:08x}  {ins.bytes.hex():<12} {ins.mnemonic} {ins.op_str}"
        note = ""
        m = ins.mnemonic
        ops = ins.op_str
        if m == "ldr" and "[pc" in ops:
            import re
            mm = re.match(r'^(\w+), \[pc(?:, #(0x[0-9a-f]+|\d+))?\]', ops)
            if mm:
                imm = int(mm.group(2), 0) if mm.group(2) else 0
                t = ins.address + 8 + imm
                val = w(t)
                reg[mm.group(1)] = val
                note = f"; pool@{t:08x} = {val:08x}" if val is not None else f"; pool@{t:08x} = ??"
        elif m == "ldr" and ("[r" in ops) and ", #" in ops:
            pass
        elif m == "mov" and "#" in ops:
            import re
            mm = re.match(r'^(\w+), #(\w+)$', ops)
            if mm:
                try:
                    reg[mm.group(1)] = int(mm.group(2), 0)
                except ValueError:
                    pass
        elif m == "str" and "[r" in ops:
            import re
            mm = re.match(r'^(\w+), \[(\w+)(?:, #(0x[0-9a-f]+|\d+|-\w+))?\]', ops)
            if mm:
                rv = reg.get(mm.group(2))
                if rv is not None:
                    off2 = mm.group(3)
                    if off2:
                        try:
                            rv = rv + int(off2, 0)
                        except ValueError:
                            rv = None
                    if rv is not None:
                        vv = reg.get(mm.group(1))
                        vs = f"{vv:08x}" if vv is not None else "?"
                        note = f"; WRITE [{rv:08x}] = {vs}"
        print(line + note)
        if len([1]) and m in ("pop",) or ops.startswith("pc}") :
            pass

if __name__ == "__main__":
    va = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    run(va, n)
