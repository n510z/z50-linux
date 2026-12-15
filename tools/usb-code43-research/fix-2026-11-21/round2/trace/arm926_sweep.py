#!/usr/bin/env python
# ARM926 image (inside EG @0x119EC030-0x11C32EF0): literal pool sweep for MMIO constants
d = open(r"C:/z50tmp/eg1630_026000.bi", "rb").read()
LO, HI = 0x119EC030, 0x11C32EF0
ranges = [
    (0x04260000, 0x0426FFFF, "0x0426xxxx"),
    (0x04250000, 0x0427FFFF, "0x0425-0x0427"),
    (0x04280000, 0x0428FFFF, "0x0428xxxx"),
    (0x04290000, 0x0429FFFF, "0x0429xxxx"),
    (0x2AA00000, 0x2AAFFFFF, "0x2AAxxxxx USB"),
    (0x2B000000, 0x2B2FFFFF, "0x2B0-0x2B2 USB/brg"),
    (0x1D000000, 0x1D0FFFFF, "0x1D0xxxxx"),
    (0x1B100000, 0x1B1FFFFF, "0x1B1xxxxx"),
    (0x19000000, 0x1900FFFF, "0x1900xxxx"),
    (0x28000000, 0x2800FFFF, "0x2800xxxx"),
    (0x2C000000, 0x2C0BFFFF, "0x2C0xxxxx SIO"),
    (0x20140000, 0x2015FFFF, "0x2014xxxx LCD"),
    (0x04300000, 0x0431FFFF, "0x0430xxxx A926 GIC"),
    (0x04008000, 0x0400FFFF, "0x0400xxxx"),
]
hits = {}
for off in range(LO - 0x10020000, HI - 0x10020000, 4):
    v = int.from_bytes(d[off:off+4], "little")
    for lo, hi, name in ranges:
        if lo <= v <= hi:
            hits.setdefault(name, []).append((0x10020000 + off, v))
            break
for name in sorted(hits):
    rows = sorted(hits[name])
    print("--- %s : %d hits ---" % (name, len(rows)))
    for va, v in rows[:120]:
        print("  VA 0x%08X: 0x%08X" % (va, v))
    if len(rows) > 120:
        print("  ... +%d more" % (len(rows) - 120))
