"""Lean sweep: code region only (file offsets 0..0x600000), Thumb + ARM.
Writes refs into target ranges only. Read-only.
"""
import re, struct, json
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

PATH = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
LIMIT = 0x600000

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

eg = open(PATH, "rb").read()
code = eg[:LIMIT]

# raw slots in code region
slots = {}
for i in range(0, LIMIT - 3, 4):
    wv = struct.unpack_from("<I", code, i)[0]
    if which_range(wv):
        slots[BASE + i] = wv
print("raw slots in code region:", len(slots))
from collections import Counter
c = Counter(which_range(v) for v in slots.values())
print(dict(c))

def sweep(mode):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if mode == "thumb" else CS_MODE_ARM)
    md.skipdata = True
    out = []
    movw = {}
    seq = 0
    for ins in md.disasm_lite(code, BASE):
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
        elif mnem == "ldr":
            m = re.match(r'^(\w+), \[pc(?:, #(-?0x[0-9a-f]+|-?\d+))?\]$', op_str)
            if m:
                imm = int(m.group(2), 0) if m.group(2) else 0
                if mode == "thumb":
                    t = ((addr + 4) & ~3) + imm
                    t2 = (addr + 4) + imm
                else:
                    t = addr + 8 + imm
                    t2 = None
                if t in slots:
                    out.append(("ldr", addr, mode, m.group(1), t, slots[t], which_range(slots[t])))
                elif t2 is not None and t2 in slots:
                    out.append(("ldr", addr, mode, m.group(1), t2, slots[t2], which_range(slots[t2])))
    return out

th = sweep("thumb")
ar = sweep("arm")
print("thumb refs:", len(th), " arm refs:", len(ar))
allrefs = sorted(set(th + ar))
json.dump(allrefs, open("lean_refs_eg.json", "w"), indent=1)
for kind, addr, mode, reg, tgt, val, rng in allrefs:
    print(f"{kind:6s} @{addr:08x} ({mode}) {reg} <- [{tgt:08x}] = {val:08x}  {rng}")
