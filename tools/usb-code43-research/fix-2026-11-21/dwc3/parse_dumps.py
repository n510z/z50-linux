# Parse S70L stock dumps: build a map of live registers in USB windows.
import json, sys, os

BASE = r"Z:/proshivka/линукс/out/debug-s70l"
OUT = r"Z:/proshivka/mv10/tmp/usb43-fix-2026-11-21/dwc3"

def load(jf):
    with open(jf, encoding="utf-8") as f:
        return json.load(f)

def dump_json(jf, only_nonzero=True):
    d = load(jf)
    print("### %s (started %s)" % (os.path.relpath(jf, BASE), d.get("started")))
    for b in d["blocks"]:
        if not b.get("done"):
            continue
        words = b.get("words", {})
        vals = [(int(k, 16), int(v, 16)) for k, v in words.items()]
        nz = [(a, v) for a, v in vals if v]
        if only_nonzero and not nz:
            continue
        if only_nonzero:
            line = " ".join("%08x=%08x" % (a, v) for a, v in nz)
        else:
            line = " ".join("%08x=%08x" % (a, v) for a, v in vals)
        print("  %s: %s" % (b["name"], line))

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "dump2"):
        dump_json(os.path.join(BASE, "usb-dump2", "dump.json"), only_nonzero=False)
    if which in ("all", "dump3"):
        dump_json(os.path.join(BASE, "usb-dump3", "dump.json"), only_nonzero=True)
    if which in ("all", "dump1"):
        dump_json(os.path.join(BASE, "dump-1", "dump.json"), only_nonzero=False)
    if which in ("all", "dumpid"):
        dump_json(os.path.join(BASE, "dump-id", "dump.json"), only_nonzero=False)
