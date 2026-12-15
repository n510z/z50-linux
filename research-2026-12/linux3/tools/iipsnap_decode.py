"""Decode A:\\PISnn.BIN from nka/z50_iip_snap.c (PIS1).

Usage: python iipsnap_decode.py PIS00.BIN [out.txt]
Prints per-snapshot job parameters + LCH, which words of the IIP graph change between frames,
and a full word dump of the first playback snapshot (for replay from Linux).
"""
import struct, sys
from pathlib import Path

NREG_MAX = 16


def load(path):
    b = Path(path).read_bytes()
    magic, ver, snaps, nreg, snap_bytes, start, end, status, polls, changes, gap, _ = struct.unpack_from("<12I", b, 0)
    assert magic == 0x31534950, hex(magic)
    regs = [struct.unpack_from("<2I", b, 48 + 8 * i) for i in range(nreg)]
    hdr = 48 + 8 * nreg
    out = []
    for s in range(snaps):
        o = hdr + s * snap_bytes
        if o + snap_bytes > len(b):
            break
        head = struct.unpack_from("<8I", b, o)
        o += 32
        data = {}
        for a, n in regs:
            data[a] = list(struct.unpack_from("<%dI" % (n // 4), b, o))
            o += n
        out.append((head, data))
    meta = dict(version=ver, snaps=snaps, status=status, polls=polls, changes=changes,
                max_gap=gap, ms=end, regions=regs)
    return meta, out


def word(data, regs, addr):
    for a, n in regs:
        if a <= addr < a + n:
            return data[a][(addr - a) // 4]
    return None


def main():
    meta, snaps = load(sys.argv[1])
    regs = meta["regions"]
    lines = []
    p = lines.append
    p("meta: " + ", ".join("%s=%s" % (k, v) for k, v in meta.items() if k != "regions"))
    p("regions: " + ", ".join("0x%08x+0x%x" % r for r in regs))
    p("")
    p(" #   t_ms    out_addr   LYSA       LISIZE     LIDT0      job[0..13] @0xc1f67ac0")
    for i, (h, d) in enumerate(snaps):
        job = d[0xc1f67ac0][:14]
        p("%2d %7d  %08x  %08x  %08x  %08x  %s" % (i, h[0], h[1], h[2], h[3], h[4], " ".join("%08x" % w for w in job)))
    p("")
    p("movie w/h @0xc1f6a89c: %s" % [hex(word(snaps[-1][1], regs, a) or 0) for a in (0xc1f6a89c, 0xc1f6a8a0)])
    p("pool10 @0xc1f76880: %s" % " ".join("%08x" % w for w in snaps[-1][1][0xc1f76880][:12]))
    p("pool11 @0xc1f768b0: %s" % " ".join("%08x" % w for w in snaps[-1][1][0xc1f76880][12:24]))
    p("")
    play = [s for s in snaps[1:] if s[0][1]]
    if len(play) >= 2:
        base = play[0][1][0xc1f591e0]
        var = set()
        for _, d in play[1:]:
            for k, (x, y) in enumerate(zip(base, d[0xc1f591e0])):
                if x != y:
                    var.add(k)
        p("graph words that change between frames: " + ", ".join("0x%08x" % (0xc1f591e0 + 4 * k) for k in sorted(var)))
        p("")
    ref = play[0][1] if play else snaps[0][1]
    for a, n in regs:
        p("== 0x%08x +0x%x" % (a, n))
        ws = ref[a]
        for k in range(0, len(ws), 8):
            p("%08x: %s" % (a + 4 * k, " ".join("%08x" % w for w in ws[k:k + 8])))
        p("")
    text = "\n".join(lines)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
    print(text if len(text) < 20000 else text[:20000] + "\n...")


if __name__ == "__main__":
    main()
