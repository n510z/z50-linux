#!/usr/bin/env python3
# LCH (JDSDISP video layer, 0x20144000) probe: register dump and NV12 + built-in resize test.
#   Z50MEM=/tmp/mem chroot /run/z50-x/root /usr/bin/python3 /tmp/lch_probe.py dump
#   ... lch_probe.py rsz [hold=6] [m=1] [n=2] [bil=1] [fmt=4] [apply=none|trg]
# rsz: writes a 1440x810 NV12 test card into 0xdfe00000 (the player's LCH buffers; do not run
# while z50play4k is showing), points LCH at it with IFMT=fmt and LRSZ M/N, holds, restores.
# Card: 16 vertical bars (90 px each in the source) with a white line every 4th bar,
# a white horizontal band in the middle, left half reddish / right half bluish.
# Seen on LCD: 16 bars across 720 px  -> resize 1/2 works; 8 bars -> no resize (1:1 crop).
import mmap, os, sys, time

PAGE = 4096
fd = os.open(os.environ.get('Z50MEM', '/dev/mem'), os.O_RDWR | os.O_SYNC)


class Win:
    def __init__(self, phys, size):
        base = phys & ~(PAGE - 1)
        self.off = phys - base
        self.m = mmap.mmap(fd, (size + self.off + PAGE - 1) & ~(PAGE - 1),
                           mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=base)
        self.w = memoryview(self.m).cast('I')

    def rd(self, o):
        return self.w[(self.off + o) >> 2]

    def wr(self, o, v):
        self.w[(self.off + o) >> 2] = v & 0xffffffff


opts = dict(a.split('=', 1) if '=' in a else (a, '1') for a in sys.argv[2:])
test = sys.argv[1] if len(sys.argv) > 1 else 'dump'
LCH = Win(0x20144000, 0x1000)
GR0 = Win(0x20146000, 0x1000)   # desktop OSD layer, GRALP +0x880
BUF = 0xDFE00000
SW, SH = 1440, 810
CY = BUF
CC = BUF + 0x120000   # 1440*810 = 0x11cc40 < 0x120000; C ends at 0xdffae620


def dump():
    print('LCH 0x20144000 non-zero words:')
    for o in range(0, 0x700, 4):
        v = LCH.rd(o)
        if v:
            print('  +%03x = %08x' % (o, v))


SAVE = [0x100, 0x200, 0x204, 0x208, 0x210, 0x214, 0x220, 0x224, 0x240, 0x250, 0x260,
        0x400, 0x404, 0x408, 0x40c, 0x600]


def card():
    m = Win(BUF, 0x200000)
    mb = memoryview(m.m)[m.off:m.off + 0x200000]
    row = bytearray(SW)
    for x in range(SW):
        b = x // 90
        v = 40 + (b * 12)
        if x % 360 < 4:
            v = 235
        row[x] = v
    white = bytes([235]) * SW
    for y in range(SH):
        o = y * SW
        mb[o:o + SW] = white if 395 <= y < 415 else row
    crow = bytearray(SW)
    for x in range(0, SW, 2):
        if x < SW // 2:
            crow[x], crow[x + 1] = 100, 200   # U low, V high -> red
        else:
            crow[x], crow[x + 1] = 200, 100   # blue
    co = CC - BUF
    for y in range(SH // 2):
        mb[co + y * SW:co + (y + 1) * SW] = crow


def rsz():
    hold = float(opts.get('hold', '6'))
    m, n = int(opts.get('m', '1')), int(opts.get('n', '2'))
    fmt = int(opts.get('fmt', '4'))
    bil = int(opts.get('bil', '1'))
    saved = {o: LCH.rd(o) for o in SAVE}
    print('saved:', ' '.join('%03x=%08x' % (o, v) for o, v in saved.items()))
    alp = GR0.rd(0x880)
    card()
    lidt = (saved[0x200] & ~0x1f) | fmt
    try:
        LCH.wr(0x240, SW)
        LCH.wr(0x250, SW)
        LCH.wr(0x204, (SH << 16) | SW)
        LCH.wr(0x400, bil)
        LCH.wr(0x404, (n << 8) | m)
        LCH.wr(0x408, (n << 8) | m)
        LCH.wr(0x210, CY)
        LCH.wr(0x220, CC)
        LCH.wr(0x200, lidt)
        GR0.wr(0x880, 0)
        if opts.get('apply') == 'trg':
            LCH.wr(0x100, saved[0x100] & ~1)
            time.sleep(0.05)
            LCH.wr(0x100, saved[0x100])
        time.sleep(0.1)
        print('now:  ', ' '.join('%03x=%08x' % (o, LCH.rd(o)) for o in SAVE))
        time.sleep(hold)
    finally:
        GR0.wr(0x880, alp)
        for o in (0x200, 0x204, 0x240, 0x250, 0x400, 0x404, 0x408, 0x210, 0x220):
            LCH.wr(o, saved[o])
        if opts.get('apply') == 'trg':
            LCH.wr(0x100, saved[0x100] & ~1)
            time.sleep(0.05)
            LCH.wr(0x100, saved[0x100])
        print('restored:', ' '.join('%03x=%08x' % (o, LCH.rd(o)) for o in SAVE))


{'dump': dump, 'rsz': rsz}[test]()
