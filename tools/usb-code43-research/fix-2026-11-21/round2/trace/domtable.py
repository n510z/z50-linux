#!/usr/bin/env python
d = open(r"C:/z50tmp/eg1630_026000.bi", "rb").read()
b = 0x10020000
targets = {0x04281020, 0x04281028, 0x0428102C, 0x04281030, 0x04281048, 0x04281058, 0x0428105C, 0x04281000, 0x04281004, 0x04281014, 0x04281018, 0x0428101C}
hits = []
for off in range(0, len(d) - 4, 4):
    v = int.from_bytes(d[off:off+4], "little")
    if v in targets:
        hits.append((b + off, v))
clusters = []
cur = []
for va, v in hits:
    if cur and va - cur[-1][0] > 0x80:
        clusters.append(cur)
        cur = []
    cur.append((va, v))
if cur:
    clusters.append(cur)
for c in clusters:
    if len(c) >= 3:
        print("--- cluster at 0x%08X, %d words ---" % (c[0][0], len(c)))
        for va, v in c[:40]:
            print("   0x%08X: 0x%08X" % (va, v))
