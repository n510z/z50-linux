"""Literal-pool + movw/movt sweep for MMIO constants in target ranges.
Inputs: EG image (base 0x10020000) and HWBOOT ROM (base 0x10000000).
Read-only. Outputs report into eg-re/.
"""
import re, sys, json, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

RANGES = [
    ("0428-0429", 0x04280000, 0x0429FFFF),
    ("0400-041F", 0x04000000, 0x041FFFFF),
    ("1D00-1D0F", 0x1D000000, 0x1D0FFFFF),
    ("2800",      0x28000000, 0x2801FFFF),
    ("2AA0-2AA3", 0x2AA00000, 0x2AA3FFFF),
    ("2014A-2014F", 0x2014A000, 0x2014FFFF),
    ("2B00",      0x2B000000, 0x2B00FFFF),
]

def which_range(v):
    for name, lo, hi in RANGES:
        if lo <= v <= hi:
            return name
    return None

LDR_PC_RE = re.compile(r'^(\w+), \[pc(?:, #(-?0x[0-9a-f]+|-?\d+))?\]$')

def sweep(data, base, thumb=True, arm_from=None, arm_to=None, tag=""):
    """Yield events: ('ldr', insn_va, mode, reg, target_va) and ('movwmt', movt_va, val, movw_va)."""
    events = []
    for mode, lo, hi in (("thumb", 0, len(data)) if thumb else ("-", 0, 0),
                          ("arm", arm_from, arm_to) if arm_from is not None else ("-", 0, 0)):
        if mode == "-":
            continue
        md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if mode == "thumb" else CS_MODE_ARM)
        md.skipdata = True
        movw = {}  # reg -> (seq, val, va)
        seq = 0
        for ins in md.disasm_lite(data[lo:hi], base + lo):
            seq += 1
            addr, size, mnem, op_str = ins
            if mnem in ("movw", "movt"):
                m = re.match(r'^(\w+), #0x[0-9a-f]+$', op_str)
                if m:
                    reg = m.group(1)
                    try:
                        imm = int(op_str.rsplit('#', 1)[1], 0)
                    except ValueError:
                        continue
                    if mnem == "movw":
                        movw[reg] = (seq, imm, addr)
                    else:
                        if reg in movw and seq - movw[reg][0] < 64:
                            val = (imm << 16) | movw[reg][1]
                            r = which_range(val)
                            if r:
                                events.append(("movwmt", addr, mode, reg, val, movw[reg][2], r))
                        else:
                            movw.pop(reg, None)
                continue
            if mnem == "ldr" or (mnem == "ldr.w"):
                m = LDR_PC_RE.match(op_str)
                if m:
                    reg = m.group(1)
                    imm = int(m.group(2), 0) if m.group(2) else 0
                    if mode == "thumb":
                        cands = [((addr + 4) & ~3) + imm, (addr + 4) + imm]
                    else:
                        cands = [addr + 8 + imm, ((addr + 4) & ~3) + imm]
                    for t in cands:
                        events.append(("ldr", addr, mode, reg, t, None, None))
    return events

def raw_slots(data, base):
    out = []
    for i in range(0, len(data) - 3, 4):
        w = struct.unpack_from("<I", data, i)[0]
        r = which_range(w)
        if r:
            out.append((base + i, w, r))
    return out

def dis_ctx(data, base, va, mode, n_before=6, n_after=28):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if mode == "thumb" else CS_MODE_ARM)
    md.skipdata = True
    off = va - base - n_before * 2
    off = max(0, off)
    lines = []
    got = 0
    for ins in md.disasm(data[off:], base + off):
        mark = ">>" if ins.address == va else "  "
        lines.append(f"{mark} {ins.address:08x}  {ins.bytes.hex():<12} {ins.mnemonic} {ins.op_str}")
        if ins.address >= va:
            got += 1
        if got > n_after:
            break
    return lines

def run(path, base, tag, arm_zone=None):
    data = open(path, "rb").read()
    print(f"=== {tag}: {path} size={len(data)} base={base:#x} ===")
    slots = raw_slots(data, base)
    print(f"raw 4-aligned words in ranges: {len(slots)}")
    by_range = {}
    for va, w, r in slots:
        by_range.setdefault(r, []).append((va, w))
    for r in sorted(by_range):
        print(f"  range {r}: {len(by_range[r])} slots")
    slots_by_va = {va: w for va, w, r in slots}
    ev = sweep(data, base, thumb=True, arm_from=arm_zone[0] if arm_zone else None,
               arm_to=arm_zone[1] if arm_zone else None)
    # ldr refs that land on a slot
    refs = []
    for kind, addr, mode, reg, tgt, extra, rng in ev:
        if kind == "ldr" and tgt in slots_by_va:
            refs.append((addr, mode, reg, tgt, slots_by_va[tgt]))
    refs = sorted(set(refs))
    print(f"ldr-literal refs into ranges: {len(refs)}")
    movwmt = [e for e in ev if e[0] == "movwmt"]
    print(f"movw/movt pairs into ranges: {len(movwmt)}")
    out = []
    out.append(f"===== {tag} {path} base={base:#x} =====")
    out.append(f"raw slots: {len(slots)}")
    for r in sorted(by_range):
        vals = sorted(set(w for _, w in by_range[r]))
        out.append(f"-- range {r}: {len(by_range[r])} slots, {len(vals)} unique values")
        for va, w in by_range[r]:
            out.append(f"   slot@{va:08x} = {w:08x}")
    out.append(f"===== LDR-literal refs: {len(refs)} =====")
    for addr, mode, reg, tgt, val in refs:
        rng = which_range(val)
        out.append(f"--- ldr at {addr:08x} ({mode}) {reg} <- [{tgt:08x}] = {val:08x} range {rng}")
        out.extend(dis_ctx(data, base, addr, mode))
    out.append(f"===== MOVW/MOVT pairs: {len(movwmt)} =====")
    for kind, addr, mode, reg, val, mw_va, rng in movwmt:
        out.append(f"--- movwmt at {addr:08x} ({mode}) {reg} = {val:08x} (movw@{mw_va:08x}) range {rng}")
        out.extend(dis_ctx(data, base, mw_va, mode))
    rep = "\n".join(out)
    fn = f"sweep_report_{tag}.txt"
    open(fn, "w", encoding="utf-8").write(rep)
    json.dump({"refs": [list(x) for x in refs],
               "movwmt": [list(x[1:]) for x in movwmt],
               "n_slots": len(slots)}, open(f"refs_{tag}.json", "w"), indent=1)
    print(f"report -> {fn}, refs_{tag}.json")
    return refs, movwmt, slots

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("eg", "both"):
        run(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi", 0x10020000, "eg",
            arm_zone=(0x0000, 0x10000))
    if which in ("hw", "both"):
        run(r"Z:/proshivka/mv10/evidence/camera/HWBOOT-4-2026-11-14.BIN", 0x10000000, "hwboot",
            arm_zone=(0x0000, 0x1FFFF))
