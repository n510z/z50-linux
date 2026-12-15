"""Decode A:\\PIRnn.BIN from nka/z50_iip_regs.c (PIR1): IIP registers at 0x20100000 during stock playback.

Usage: python iipregs_decode.py PIR00.BIN [out.txt]
Map (abaeyens/qemu-expeed iip_regs.h): +0x18/1c/20 status, +0x400+0x40n windows
(+0x10 pitch0, +0x14 pitch1, +0x20 w|h<<16, +0x24 addr0, +0x28 addr1), +0x800+0x20k unit blocks
(+0 start, +0x10 command list, +0x14 load), +0x2000+0x100ch channels.
"""
import struct, sys
from collections import defaultdict
from pathlib import Path

BLOCK_OWNER = [
    0x25, 0x26, 0x27, 0x00, 0x28, 0x29, 0x2a, 0x2b, 0x2d, 0x22, 0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x48, 0x49,
    0x41, 0x44, 0x42, 0x43, 0x2e, 0x00, 0x00, 0x00, 0x00, 0x4a, 0x4b, 0x37, 0x38, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x2c, 0x00, 0x2f, 0x30, 0x45, 0x46, 0x39, 0x3a, 0x3b, 0x3c, 0x3d, 0x3e, 0x3f, 0x40, 0x47, 0x23, 0x24,
]


def main():
    b = Path(sys.argv[1]).read_bytes()
    h = struct.unpack_from("<16I", b, 0)
    assert h[0] == 0x31524950, hex(h[0])
    out = []
    p = out.append
    p("version=%d bytes=%d blocks=%d end_ms=%d status=%d snaps=%d polls=%d changes=%d" % (h[1:4] + h[5:10]))
    snaps = defaultdict(dict)
    o = 64
    while o + 16 <= len(b):
        tag, addr, n, t = struct.unpack_from("<4I", b, o)
        o += 16
        if not n or o + n > len(b):
            break
        snaps[tag & 0xffff][(tag >> 16) & 0xff] = (addr, t, list(struct.unpack_from("<%dI" % (n // 4), b, o)))
        o += n
    for s in sorted(snaps):
        d = snaps[s]
        job = d.get(1, (0, 0, []))[2]
        iip = d.get(2, (0, 0, []))[2]
        ch = d.get(3, (0, 0, []))[2]
        t = d.get(2, (0, 0, []))[1]
        p("")
        p("=== snapshot %d t=%d ms  job in Y %08x out Y %08x" % (s, t, job[0] if job else 0, job[4] if job else 0))
        if not iip:
            continue
        p("ctl 0x000..0x07c: " + " ".join("%08x" % w for w in iip[:32]))
        for n_ in range(16):
            w = iip[(0x400 + 0x40 * n_) // 4:(0x440 + 0x40 * n_) // 4]
            if any(w):
                p("win %2d: en %08x pitch %x/%x  wh %08x  a0 %08x a1 %08x | %s" % (
                    n_, w[0], w[4], w[5], w[8], w[9], w[10], " ".join("%08x" % x for x in w)))
        for k, owner in enumerate(BLOCK_OWNER):
            off = 0x800 + 0x20 * k
            if off + 0x20 > 0xc00:
                break
            w = iip[off // 4:(off + 0x20) // 4]
            if any(w):
                p("unit 0x%02x @+0x%03x: %s" % (owner, off, " ".join("%08x" % x for x in w)))
        for c in range(0, len(ch), 8):
            if any(ch[c:c + 8]):
                p("ch +0x%04x: %s" % (0x2000 + 4 * c, " ".join("%08x" % x for x in ch[c:c + 8])))
        for kind in (5, 6):                                   # v2 extra IIP ranges
            if kind in d:
                a, _, w = d[kind]
                p("v2 %08x..%08x nonzero: " % (a, a + 4 * len(w)) +
                  " ".join("%04x=%08x" % (a - 0x20100000 + 4 * k, x) for k, x in enumerate(w) if x))
    text = "\n".join(out)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
    print(text if len(text) < 30000 else text[:30000] + "\n...")


if __name__ == "__main__":
    main()
