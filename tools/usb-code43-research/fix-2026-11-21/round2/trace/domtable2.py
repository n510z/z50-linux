#!/usr/bin/env python
d = open(r"C:/z50tmp/eg1630_026000.bi", "rb").read()
b = 0x10020000
def clusters_for(vals, label, minlen=3, gap=0x80, maxshow=25):
    hits = []
    for off in range(0, len(d) - 4, 4):
        v = int.from_bytes(d[off:off+4], "little")
        if any(lo <= v <= hi for lo, hi in vals):
            hits.append((b + off, v))
    out = []
    cur = []
    for va, v in hits:
        if cur and va - cur[-1][0] > gap:
            out.append(cur)
            cur = []
        cur.append((va, v))
    if cur:
        out.append(cur)
    print("### %s: %d words, %d clusters, %d big clusters" % (label, len(hits), len(out), sum(1 for c in out if len(c) >= minlen)))
    for c in out:
        if len(c) >= minlen:
            print("--- cluster 0x%08X (%d) ---" % (c[0][0], len(c)))
            for va, v in c[:maxshow]:
                print("   0x%08X: 0x%08X" % (va, v))

# bridge/interconnect candidates
clusters_for([(0x04281040, 0x0428107F)], "0x0428104x-7x (bridge regs incl 0x48)")
clusters_for([(0x19000000, 0x1901FFFF)], "0x1900xxxx GPV/RIb", minlen=4, maxshow=15)
clusters_for([(0x1B110000, 0x1B11FFFF)], "0x1B11xxxx EXS-style", minlen=3, maxshow=10)
clusters_for([(0x1D020000, 0x1D02FFFF)], "0x1D02xxxx CLKSTOP-style", minlen=3, maxshow=10)
