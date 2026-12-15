"""Decode A:\\PIFnn.BIN from nka/z50_iip_find.c (PIF1).

Usage: python iipfind_decode.py PIF00.BIN [out.txt]
"""
import struct, sys
from collections import defaultdict, Counter
from pathlib import Path


def load(path):
    b = Path(path).read_bytes()
    h = struct.unpack_from("<16I", b, 0)
    assert h[0] == 0x31464950, hex(h[0])
    meta = dict(version=h[1], bytes=h[2], blocks=h[3], end_ms=h[5], status=h[6], phases=h[7],
                polls=h[8], changes=h[9], scan_hits=h[10])
    o = 64
    blocks = []
    while o + 16 <= min(len(b), h[2] or len(b)):
        tag, addr, n, t = struct.unpack_from("<4I", b, o)
        o += 16
        if o + n > len(b):
            break
        words = list(struct.unpack_from("<%dI" % (n // 4), b, o))
        o += n
        ph, kind, idx = chr(tag >> 24), chr((tag >> 16) & 255), tag & 0xffff
        blocks.append((ph, kind, idx, addr, t, words))
    return meta, blocks


def main():
    meta, blocks = load(sys.argv[1])
    out = []
    p = out.append
    p("meta: " + ", ".join("%s=%s" % kv for kv in meta.items()))
    by = defaultdict(dict)
    for ph, kind, idx, addr, t, w in blocks:
        by[(kind, idx)][ph] = (addr, t, w)
    p("phases/time: " + ", ".join(sorted({"%s@%d" % (ph, t) for ph, k, i, a, t, w in blocks if k == "C" and i == 0})))
    p("")
    # CRG differences
    for idx in (0, 1):
        ph = by.get(("C", idx), {})
        if not ph:
            continue
        addr = next(iter(ph.values()))[0]
        p("== CRG 0x%08x: words that differ between phases %s" % (addr, "".join(sorted(ph))))
        n = len(next(iter(ph.values()))[2])
        for k in range(n):
            vals = {x: ph[x][2][k] for x in ph}
            if len(set(vals.values())) > 1:
                p("  0x%08x  %s" % (addr + 4 * k, "  ".join("%s=%08x" % (x, vals[x]) for x in sorted(vals))))
        p("  (phase A full) " + " ".join("%08x" % v for v in ph.get("A", ph[next(iter(ph))])[2]))
        p("")
    # pipe objects: MMIO-looking words
    p("== pipe objects (pointer table 0xc1d86e10), words 0x2xxxxxxx / changing")
    for i in range(10):
        ph = by.get(("P", i), {})
        if not ph:
            continue
        src = ph.get("B") or ph.get("A")
        addr = src[0]
        p(" pipe %d @0x%08x" % (i, addr))
        for k, v in enumerate(src[2]):
            others = {x: ph[x][2][k] for x in ph}
            if (v >> 28) == 2 or len(set(others.values())) > 1:
                p("   +0x%03x  %s" % (4 * k, "  ".join("%s=%08x" % (x, others[x]) for x in sorted(others))))
    p("")
    # RAM regions with 0x2xxxxxxx values
    for ri in range(4):
        ph = by.get(("R", ri), {})
        src = ph.get("B") or ph.get("A")
        if not src:
            continue
        hits = [(src[0] + 4 * k, v) for k, v in enumerate(src[2]) if (v >> 28) == 2]
        p("== region R%d 0x%08x: 0x2xxxxxxx words: %s" % (ri, src[0], ", ".join("%08x=%08x" % h for h in hits[:60])))
    p("")
    # scan
    for ph, kind, idx, addr, t, w in blocks:
        if kind != "S":
            continue
        pairs = list(zip(w[0::2], w[1::2]))
        c = Counter(v for a, v in pairs)
        p("== RAM scan phase %s: %d hits, %d distinct values" % (ph, len(pairs), len(c)))
        first = {}
        for a, v in pairs:
            first.setdefault(v, []).append(a)
        for v in sorted(c):
            p("  %08x x%-4d at %s" % (v, c[v], " ".join("%08x" % a for a in first[v][:6])))
    text = "\n".join(out)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
    print(text if len(text) < 30000 else text[:30000] + "\n...")


if __name__ == "__main__":
    main()

