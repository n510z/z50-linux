# Dump full-page bin files from debug-s70l into word maps (stock firmware, USB working).
import os, struct, json, sys

BASE = r"Z:/proshivka/линукс/out/debug-s70l"

def words(rel, limit=None):
    p = os.path.join(BASE, rel)
    if not os.path.exists(p):
        return []
    data = open(p, "rb").read()
    if rel.endswith(".json"):
        return []
    n = len(data) // 4
    if limit:
        n = min(n, limit)
    # address from filename suffix (last 8 hex chars before .bin)
    name = os.path.basename(rel)[:-4]
    try:
        base = int(name.split("_")[-1], 16)
    except ValueError:
        base = 0
    return [(base + 4 * i, v) for i, v in enumerate(struct.unpack("<%dI" % n, data[:4 * n]))]

def show(rel, limit=None):
    ws = words(rel, limit)
    print("### %s (%d words)" % (rel, len(ws)))
    for a, v in ws:
        if v:
            print("  %08x = %08x" % (a, v))

if __name__ == "__main__":
    sel = sys.argv[1] if len(sys.argv) > 1 else "all"
    groups = {
        "c0": ["pg-dump6/pg_2aa0c000.bin"],
        "glue": ["pg-dump6/pg_2aa20000.bin", "pg-dump6/pg_2aa21000.bin", "pg-dump6/pg_2aa22000.bin",
                 "pg-dump6/pg_2aa23000.bin", "pg-dump6/pg_2aa30000.bin", "pg-dump6/pg_2aa31000.bin",
                 "pg-dump6/pg_2aa32000.bin"],
        "b": ["pg-dump6/pg_2b000000.bin", "pg-dump6/pg_2b100000.bin", "pg-dump6/pg_2b200000.bin"],
        "sys": ["sys-dump5/syspg_04280000.bin", "sys-dump5/syspg_04281000.bin", "sys-dump5/syspg_04287000.bin",
                "sys-dump5/syspg_0426a000.bin", "sys-dump5/syspg_04251000.bin", "pg-dump6/pg_04280000.bin"],
        "d1": ["dump-1/dwc3_global.bin", "dump-1/dwc3_device.bin", "dump-1/usb_glue.bin", "dump-1/usb_phy.bin",
               "dump-1/exiu_2b00.bin", "dump-1/usb_ctrl_2b10.bin", "dump-1/unit_2b20.bin",
               "dump-1/gpio_04281_full.bin", "dump-1/gpio_04282.bin"],
    }
    for g, files in groups.items():
        if sel in ("all", g):
            for f in files:
                show(f)
