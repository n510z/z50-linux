# Scan EG firmware (base 0x10020000) for literal references into candidate
# interconnect/GPV/NIC regions: 0x19000000-0x1903FFFF, 0x1B100000-0x1B11FFFF,
# 0x2B100000-0x2B11FFFF, 0x1D000000-0x1D0FFFFF, 0x04290000-0x0429FFFF.
# Thumb literal pools (ldr rX, [pc, ...]) + movw/movt pairs. Read-only.
import struct, sys

path = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
data = open(path, 'rb').read()
print('EG image size', len(data))

RANGES = [
    ('GPV/19', 0x19000000, 0x1903FFFF),
    ('EXS/1B10', 0x1B100000, 0x1B11FFFF),
    ('2B10', 0x2B100000, 0x2B11FFFF),
    ('1D00', 0x1D000000, 0x1D0FFFFF),
    ('0429', 0x04290000, 0x0429FFFF),
    ('0430', 0x04300000, 0x0430FFFF),
    ('2B00', 0x2B000000, 0x2B00FFFF),
]

def rng(v):
    for name, lo, hi in RANGES:
        if lo <= v <= hi:
            return name
    return None

# literal pool words: any 4-byte word that decodes into a range
hits = {}
for off in range(0, len(data) - 3, 4):
    w = struct.unpack_from('<I', data, off)[0]
    r = rng(w)
    if r:
        hits.setdefault(r, []).append((BASE + off, w))

for r, lst in hits.items():
    print('== range %s: %d literal words' % (r, len(lst)))
    for va, w in lst[:25]:
        print('   @0x%08X = 0x%08X' % (va, w))
    if len(lst) > 25:
        print('   ... +%d more' % (len(lst) - 25))
