"""v2 sweep: literal pools + mov/mov.w/movt/movw immediates in target ranges.
EG code region (offsets 0..0x600000) and full HWBOOT. Outputs refs json + text.
"""
import re, struct, json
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

def sweep_blob(code, base, mode):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if mode == "thumb" else CS_MODE_ARM)
    md.skipdata = True
    out = []
    movw = {}
    seq = 0
    for ins in md.disasm_lite(code, base):
        seq += 1
        addr, size, mnem, op_str = ins
        if mnem in ("movw", "movt"):
            m = re.match(r'^(\w+), #0x[0-9a-f]+$', op_str)
            if m:
                r = m.group(1)
                imm = int(op_str.rsplit('#', 1)[1], 0)
                if mnem == "movw":
                    movw[r] = (seq, imm, addr)
                else:
                    if r in movw and seq - movw[r][0] < 64:
                        val = (imm << 16) | movw[r][1]
                        rng = which_range(val)
                        if rng:
                            out.append(("movwmt", addr, mode, r, val, movw[r][2], rng))
            continue
        if mnem in ("mov", "mov.w", "movs", "mvn", "mvn.w"):
            m = re.match(r'^(\w+), #(0x[0-9a-f]+|\d+)$', op_str)
            if m and mnem.startswith("mov"):
                try:
                    imm = int(m.group(2), 0)
                except ValueError:
                    continue
                rng = which_range(imm)
                if rng:
                    out.append(("movimm", addr, mode, m.group(1), imm, None, rng))
            continue
        if mnem == "ldr":
            m = re.match(r'^(\w+), \[pc(?:, #(-?0x[0-9a-f]+|-?\d+))?\]$', op_str)
            if m:
                imm = int(m.group(2), 0) if m.group(2) else 0
                if mode == "thumb":
                    t = ((addr + 4) & ~3) + imm
                    t2 = (addr + 4) + imm
                else:
                    t = addr + 8 + imm
                    t2 = None
                if mode == "thumb":
                    for tt in (t, t2):
                        if 0 <= tt - base < len(code) - 3:
                            val = struct.unpack_from("<I", code, tt - base)[0]
                            rng = which_range(val)
                            if rng:
                                out.append(("ldr", addr, mode, m.group(1), tt, val, rng))
                else:
                    if 0 <= t - base < len(code) - 3:
                        val = struct.unpack_from("<I", code, t - base)[0]
                        rng = which_range(val)
                        if rng:
                            out.append(("ldr", addr, mode, m.group(1), t, val, rng))
    return out

def run(path, base, tag, limit=None):
    data = open(path, "rb").read()
    code = data[:limit] if limit else data
    refs = []
    refs += sweep_blob(code, base, "thumb")
    # ARM sweep: whole file for HWBOOT; first 64KB for EG
    refs += sweep_blob(code[:0x10000] if limit else code, base, "arm")
    refs = sorted(set(refs))
    json.dump(refs, open(f"v2_refs_{tag}.json", "w"), indent=1)
    from collections import Counter
    print(f"=== {tag}: {len(refs)} refs ===")
    print("kinds:", Counter(r[0] for r in refs))
    print("ranges:", Counter(r[6] for r in refs))
    with open(f"v2_refs_{tag}.txt", "w") as f:
        for kind, addr, mode, reg, tgt, val, rng in refs:
            ts = f"{tgt:08x}" if tgt is not None else "-"
            vs = f"{val:08x}" if val is not None else "-"
            f.write(f"{kind} @{addr:08x} ({mode}) {reg} <- [{ts}] = {vs}  {rng}\n")
    return refs

if __name__ == "__main__":
    run(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi", 0x10020000, "eg", limit=0x600000)
    run(r"Z:/proshivka/mv10/evidence/camera/HWBOOT-4-2026-11-14.BIN", 0x10000000, "hwboot")
