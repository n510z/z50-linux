"""Forward trace from a ref address: track registers loaded with MMIO bases,
report STR (writes) and LDR (reads) through them. Thumb-2 and ARM. Read-only.
Usage: python -I trace_refs.py <va_hex> [n=70] [t|a|auto]
"""
import re, sys, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
eg = EG.read_bytes()

def word(va):
    o = va - BASE
    if 0 <= o <= len(eg) - 4:
        return struct.unpack_from("<I", eg, o)[0]
    return None

def trace(va, n=70, mode="auto"):
    # detect mode by first insn decode quality: try thumb, fallback arm
    if mode == "auto":
        offs = va - BASE
        md_t = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
        first = next(md_t.disasm(eg[offs:offs+8], va), None)
        mode = "t"
        if first is None:
            mode = "a"
        else:
            # crude: if thumb decode yields nonsense like lsls r5,r2,#6 for push {..}, try arm
            if first.mnemonic in ("ands", "lsls", "strteq", "andeq") and first.bytes[0] in (0x10, 0x08, 0x2d):
                md_a = Cs(CS_ARCH_ARM, CS_MODE_ARM)
                fa = next(md_a.disasm(eg[offs:offs+8], va), None)
                if fa and fa.mnemonic in ("push", "ldr", "mov", "sub", "b"):
                    mode = "a"
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if mode == "t" else CS_MODE_ARM)
    md.skipdata = True
    off = va - BASE
    regs = {}
    events = []
    lines = []
    count = 0
    for ins in md.disasm(eg[off:off + n * 8 + 32], va):
        count += 1
        m, ops, addr = ins.mnemonic, ins.op_str, ins.address
        note = ""
        if m == "ldr" and "[pc" in ops:
            mm = re.match(r'^(\w+), \[pc(?:, #(-?0x[0-9a-f]+|-?\d+))?\]', ops)
            if mm:
                imm = int(mm.group(2), 0) if mm.group(2) else 0
                if mode == "t":
                    t = ((addr + 4) & ~3) + imm
                else:
                    t = addr + 8 + imm
                val = word(t)
                regs[mm.group(1)] = val
                note = f"; base={val:08x}" if val is not None else "; pool=?"
        elif m.startswith("ldr") and "[" in ops:
            mm = re.match(r'^(\w+), \[(\w+)(?:, #(-?0x[0-9a-f]+|-?\d+))?\]', ops)
            if mm:
                rd, rb, imms = mm.groups()
                off2 = int(imms, 0) if imms else 0
                b = regs.get(rb)
                if b is not None:
                    events.append(("R", b + off2, rd, addr))
                    note = f"; READ [{b+off2:08x}]"
                regs[rd] = None
        elif m in ("mov", "mov.w", "movs") and "#" in ops:
            mm = re.match(r'^(\w+), #(0x[0-9a-f]+|\d+)$', ops)
            if mm:
                try:
                    regs[mm.group(1)] = int(mm.group(2), 0)
                except ValueError:
                    regs[mm.group(1)] = None
                note = f"; =0x{regs[mm.group(1)]:x}" if regs[mm.group(1)] else ""
        elif m in ("mov", "mov.w", "movs") and ops and "#" not in ops:
            mm = re.match(r'^(\w+), (\w+)$', ops)
            if mm:
                regs[mm.group(1)] = regs.get(mm.group(2))
        elif m in ("add", "adds", "add.w", "sub", "subs", "sub.w"):
            mm = re.match(r'^(\w+), (\w+), #(0x[0-9a-f]+|\d+)$', ops)
            if mm and mm.group(1) == mm.group(2):
                v = regs.get(mm.group(1))
                if v is not None:
                    d = int(mm.group(3), 0)
                    regs[mm.group(1)] = v + d if m.startswith("add") else v - d
                    note = f"; base={regs[mm.group(1)]:08x}"
            else:
                mm2 = re.match(r'^(\w+), #(-?0x[0-9a-f]+|-?\d+)$', ops)
                if mm2:
                    v = regs.get(mm2.group(1))
                    if v is not None:
                        d = int(mm2.group(2), 0)
                        regs[mm2.group(1)] = v + d if m.startswith("add") else v - d
                        note = f"; base={regs[mm.group(1)]:08x}"
        elif m in ("str", "strb", "strh", "str.w", "strb.w", "strh.w"):
            mm = re.match(r'^(\w+), \[(\w+)(?:, #(-?0x[0-9a-f]+|-?\d+))?\]', ops)
            if mm:
                rv, rb, imms = mm.groups()
                off2 = int(imms, 0) if imms else 0
                b = regs.get(rb)
                if b is not None:
                    v = regs.get(rv)
                    vs = f"{v:08x}" if v is not None else "????????"
                    events.append(("W", b + off2, vs, addr))
                    note = f"; WRITE [{b+off2:08x}] = {vs}"
        elif m == "pop" and "pc" in ops or m == "bx" and ops == "lr":
            lines.append(f"{addr:08x}  {ins.bytes.hex():<12} {m} {ops}   <-- return")
            break
        lines.append(f"{addr:08x}  {ins.bytes.hex():<12} {m} {ops}{note}")
        if count >= n:
            break
    print("\n".join(lines))
    print("--- events ---")
    for kind, a, rv, at in events:
        print(f"  {kind} [{a:08x}] = {rv if kind=='W' else ''} @ insn {at:08x}")

if __name__ == "__main__":
    va = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 70
    md = sys.argv[3] if len(sys.argv) > 3 else "auto"
    trace(va, n, md)
