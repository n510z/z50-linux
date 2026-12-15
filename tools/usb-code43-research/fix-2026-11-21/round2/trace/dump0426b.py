#!/usr/bin/env python
import json, os
BASE = "Z:/proshivka/\u043b\u0438\u043d\u0443\u043a\u0441/out/debug-s70l/"
for d in ("pg-dump6", "sys-dump5", "sys-dump7", "usb-dump2", "usb-dump3", "dump-id", "s70l-dump", "dump-1"):
    p = BASE + d + "/dump.json"
    try:
        j = json.load(open(p, encoding="utf-8"))
        blocks = j.get("blocks", [])
        kind = j.get("kind", "?")
        print("%-10s kind=%-18s started=%s blocks=%d" % (d, kind, j.get("started", "?")[:19], len(blocks)))
        for b in blocks[:6]:
            print("    ", b.get("name"), b.get("address"), b.get("length"))
    except Exception as e:
        print("%-10s ERR %s" % (d, e))
