#!/usr/bin/env python3
# SD1 trace filter: extract SD-host and clock/power MMIO from a Z50_MMIO capture.
# Usage: python -I sd1_filter.py <devices.log.gz> <INDEX.csv> <out_dir>
# Untrusted input handled by -I; all paths passed as arguments.
import gzip, re, sys, os, csv

log_gz, index_csv, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]

# windows of interest: (name, start, end)
WINDOWS = [
    ("SDHOST", 0x2A100000, 0x2A101000),   # sdhci-milbeaut f_sdh30
    ("CRG",    0x04260000, 0x04270000),   # clock/pg registers (PLL, CLKSEL area per notes)
    ("CG",     0x04280000, 0x04290000),   # gpio/power domain page
    ("GPV",    0x28000000, 0x28000010),   # NIC-400 gate (write-only)
    ("CLK1D",  0x1D020000, 0x1D030000),   # 1d02xxxx clock block
]

def win(addr):
    for name, lo, hi in WINDOWS:
        if lo <= addr < hi:
            return name
    return None

# PC -> function name map from INDEX.csv (addresses are hex, base 0x10020000)
pcmap = {}
with open(index_csv, newline='', encoding='utf-8', errors='replace') as f:
    for row in csv.DictReader(f):
        try:
            a = int(row["addr"], 16)
        except (ValueError, KeyError):
            continue
        name = row.get("name") or ("FUN_%08x" % a)
        pcmap[a] = name

BASE = 0x10020000
def pcname(pc):
    if pc in pcmap:
        return pcmap[pc]
    # nearest function at or below pc
    import bisect
    keys = sorted(pcmap.keys())  # cache lazily would be better; fine for one pass
    i = bisect.bisect_right(keys, pc) - 1
    if i >= 0 and pc - keys[i] < 0x4000:
        return "%s+%#x" % (pcmap[keys[i]], pc - keys[i])
    return "?"

line_re = re.compile(r"0x([0-9a-fA-F]+)\s+size=(\d+)\s+value=0x([0-9a-fA-F]+)\s+pc=0x([0-9a-fA-F]+)")
rw_re = re.compile(r"Z50_MMIO\s+(R|W)")

events = []  # (kind, addr, size, value, pc, label)
with gzip.open(log_gz, "rt", encoding="utf-8", errors="replace") as f:
    for line in f:
        if "Z50_MMIO" not in line:
            continue
        m = rw_re.search(line)
        if not m:
            continue
        kind = m.group(1)
        d = line_re.search(line)
        if not d:
            continue
        addr = int(d.group(1), 16)
        w = win(addr)
        if w:
            size = int(d.group(2)); value = int(d.group(3), 16); pc = int(d.group(4), 16)
            events.append((kind, addr, size, value, pc, w))

# full filtered dump, in capture order
full_path = os.path.join(out_dir, "sd_trace.txt")
with open(full_path, "w", encoding="utf-8") as f:
    for kind, addr, size, value, pc, w in events:
        f.write("%s %s 0x%08x size=%d value=0x%08x pc=0x%08x %s\n" %
                (w, kind, addr, size, value, pc, pcname(pc)))

# summary: writes per window, unique addr:value pairs for SDHOST + CRG
import collections
cnt = collections.Counter((w, k) for k, _, _, _, _, w in events)
sum_path = os.path.join(out_dir, "sd_summary.txt")
with open(sum_path, "w", encoding="utf-8") as f:
    f.write("total events matched: %d\n" % len(events))
    for key in sorted(cnt):
        f.write("%6s %s : %d\n" % (key[0], key[1], cnt[key]))
    f.write("\nSDHOST unique (addr, value) counts, writes only:\n")
    c2 = collections.Counter((a, v) for k, a, s, v, p, w in events if w == "SDHOST" and k == "W")
    for (a, v), n in sorted(c2.items()):
        f.write("  0x%08x <- 0x%08x  x%d\n" % (a, v, n))
    f.write("\nCRG/CG/GPV/CLK1D unique (addr, value) counts, writes only:\n")
    c3 = collections.Counter((w, a, v) for k, a, s, v, p, w in events if w in ("CRG","CG","GPV","CLK1D") and k == "W")
    for (w, a, v), n in sorted(c3.items()):
        f.write("  %s 0x%08x <- 0x%08x  x%d\n" % (w, a, v, n))

print("matched %d events -> %s, %s" % (len(events), full_path, sum_path))
