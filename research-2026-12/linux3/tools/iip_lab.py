#!/usr/bin/env python3
# IIP (0x20100000) lab from Linux, replaying the stock C2.60 playback resize (docs/06-IIP-STOCK-PLAYBACK).
#   mknod /run/z50-x/root/tmp/mem c 1 1
#   Z50MEM=/tmp/mem chroot /run/z50-x/root /usr/bin/python3 /tmp/iip_lab.py <test> [k=v ...]
# tests:
#   status   CRG clock/resource words only (never touches IIP MMIO)
#   on       clock on + unpark (0x04280080 bits 6-8, 0x04281040 bits 28/30/31), leaves it on
#   dump     on, then dump IIP control / windows / units (non-zero words)
#   off      park + clock stop again
#   run      on, card -> stock packets -> 720x400 NV12 at OUT, report, show on LCH for hold= s
# IIP MMIO is read only after the clock is on: with the clock stopped the AXI bus hangs (as GEVG).
import mmap, os, struct, sys, time, functools

_print = print
_LOG = None


def print(*a, **k):                     # stdout + optional fsync'ed log on the SD card (survives a hang)
    global _LOG
    _print(*a, flush=True, **k)
    path = os.environ.get('IIPLOG')
    if path:
        if _LOG is None:
            _LOG = open(path, 'a')
        _LOG.write('%.3f ' % time.time() + ' '.join(str(x) for x in a) + '\n')
        _LOG.flush()
        os.fsync(_LOG.fileno())


PAGE = 4096
fd = os.open(os.environ.get('Z50MEM', '/dev/mem'), os.O_RDWR | os.O_SYNC)


class Win:
    def __init__(self, phys, size):
        base = phys & ~(PAGE - 1)
        self.off = phys - base
        self.m = mmap.mmap(fd, (size + self.off + PAGE - 1) & ~(PAGE - 1),
                           mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=base)
        self.w = memoryview(self.m).cast('I')
        self.b = memoryview(self.m)[self.off:self.off + size]

    def rd(self, o):
        return self.w[(self.off + o) >> 2]

    def wr(self, o, v):
        self.w[(self.off + o) >> 2] = v & 0xffffffff


opts = dict(a.split('=', 1) if '=' in a else (a, '1') for a in sys.argv[2:])
test = sys.argv[1] if len(sys.argv) > 1 else 'status'

CLK = Win(0x04280000, 0x100)
RES = Win(0x04281000, 0x300)
CLK_BITS = int(opts.get('clk', '0x1ff'), 0)          # 0x04280080: stock play clears 0..8 (0x40-0x48)
RES_BITS = (1 << 28, 1 << 30, 1 << 31)               # 0x04281040: stock play clears 28/30/31


def status():
    print('clk7c=%08x clk80=%08x clk84=%08x res3c=%08x res40=%08x res44=%08x rampd58=%08x r28=%08x' % (
        CLK.rd(0x7c), CLK.rd(0x80), CLK.rd(0x84), RES.rd(0x3c), RES.rd(0x40), RES.rd(0x44), RES.rd(0x58), RES.rd(0x28)))


# CLKSTOP bit n lives in 0x04280078 + 4*(n>>5) (FUN_1020681a). Stock IIP open (FUN_1018c718):
# 0x20-0x22, 0x38-0x45; per job: 0x36 (LD unit 0x23), 0x31/0x32 (SL units 0x35/0x36).
# Stock while playing: 0x0428007c = 00b9fff8, 0x04280080 = 01ffc000.
CLK7C = int(opts.get('clk7c', '0xff460007'), 0)
R28 = int(opts.get('r28', '0xc0'), 0)          # 0x04281028 (resource 0xe8 table @0x11d14298): stock 31004110, Linux 310041d0
RAMPD = int(opts.get('rampd', '0x41c80000'), 0)   # 0x04281058: stock 20000000, Linux 61c80000 (docs/03: safe at runtime)
SAVE = '/tmp/iip_clk_saved'


def power_on():
    if not os.path.exists(SAVE):
        open(SAVE, 'w').write('%x %x %x %x' % (CLK.rd(0x7c), CLK.rd(0x80), RES.rd(0x58), RES.rd(0x28)))
    print('step clk80/unpark')
    CLK.wr(0x80, CLK.rd(0x80) & ~CLK_BITS)
    for b in RES_BITS:
        if RES.rd(0x40) & b:
            RES.wr(0x240, b)
    t = time.time()
    while RES.rd(0x40) & sum(RES_BITS):
        if time.time() - t > 0.05:
            status()
            sys.exit('unpark timeout: NOT touching IIP')
    CLK.wr(0x7c, CLK.rd(0x7c) & ~CLK7C)
    print('unit clocks on, clearing RAM_PD bits %08x' % RAMPD)
    os.sync()
    RES.wr(0x58, RES.rd(0x58) & ~RAMPD)
    print('r28 %08x -> clear %x' % (RES.rd(0x28), R28))
    RES.wr(0x28, RES.rd(0x28) & ~R28)
    time.sleep(0.001)
    status()


def power_off():
    for b in RES_BITS:
        RES.wr(0x140, b)
    if os.path.exists(SAVE):
        c7c, c80, r58, r28 = (int(x, 16) for x in open(SAVE).read().split())
        RES.wr(0x28, r28)
        CLK.wr(0x7c, c7c)
        CLK.wr(0x80, c80)
        RES.wr(0x58, r58)
        os.remove(SAVE)
    else:
        CLK.wr(0x7c, CLK.rd(0x7c) | CLK7C)
        CLK.wr(0x80, CLK.rd(0x80) | CLK_BITS)
    time.sleep(0.01)
    status()

BLOCK_OWNER = [0x25, 0x26, 0x27, 0x00, 0x28, 0x29, 0x2a, 0x2b, 0x2d, 0x22, 0x31, 0x32, 0x33, 0x34, 0x35, 0x36,
               0x48, 0x49, 0x41, 0x44, 0x42, 0x43, 0x2e, 0x00, 0x00, 0x00, 0x00, 0x4a, 0x4b, 0x37, 0x38, 0x00,
               0x00, 0x00, 0x00, 0x00, 0x2c, 0x00, 0x2f, 0x30, 0x45, 0x46, 0x39, 0x3a, 0x3b, 0x3c, 0x3d, 0x3e,
               0x3f, 0x40, 0x47, 0x23, 0x24]


def blk(uid):
    return 0x800 + 0x20 * BLOCK_OWNER.index(uid)


def dump(iip):
    print('ctl:', ' '.join('%03x=%08x' % (o, iip.rd(o)) for o in range(0, 0x400, 4) if iip.rd(o)))
    for n in range(16):
        w = [iip.rd(0x400 + 0x40 * n + 4 * k) for k in range(12)]
        if any(w):
            print('win%-2d' % n, ' '.join('%08x' % x for x in w))
    for k, uid in enumerate(BLOCK_OWNER):
        w = [iip.rd(0x800 + 0x20 * k + 4 * j) for j in range(8)]
        if any(w):
            print('unit %02x +%03x' % (uid, 0x800 + 0x20 * k), ' '.join('%08x' % x for x in w))


# ---- stock packet lists (PIS00, 0xc1f59398..0xc1f59960), replayed verbatim -------------------------
def L(s):
    return [int(x, 16) for x in s.split()]


LD = L('11040000 00000000 00000030 00000202 11510200' + ' 00000000' * 0x50 + ' 01040400 00000020 00000000 00000020')
RSZ = '111c0000 00000000 00000000 00000000 00000000 %s 1000001b 00004000 00000300 00000000 00000000 00000001 ' \
      '00000000 00100000 00100000 00100000 00000000 000000ff 000000ff 000000ff 000000ff 00010001 TBL 00000000 ' \
      '00000000 00000000 00000000 00000000 01040078 00000001 00000000 00000000'
OUT = '110a0000 00000000 00000000 00010000 00000000 00000000 00000000 %s 00000000 00000000 ' \
      '11080040 02cf0000 018f0000 00800080 00020002 00000000 00000000 00000000 ' \
      '01110080 00000000 00000000 00000000 000000ff 00000000 000000ff 00000000 00000000 00000000 00000000 ' \
      '00003fff 00004000 00003fff 00004000 00000000 00000000'
COL = L('11020000 00ff00ff 110f0020 01a01000 7b3d0323 0fd70000 01ef7e3b 7ed70000 016d0fbc 00000000 10000000 '
        '00000001 00000001 00000080 00000000 00000000 00000000 11050060 000000ff 000000ff 000000ff 000000ff '
        '01070080 00000000 00000000 00000000 00000000 00000000 00000000')
SCALE = L('00000000 00000000 00055555 00000000 00000000 00056666 019002d0 00000000')


def check_list(ws, name):
    i = 0
    while True:
        h = ws[i]
        n = (h >> 16) & 0xff
        i += n
        if not (h >> 24) & 0x10:
            break
    assert i == len(ws), '%s: list length %d != %d' % (name, i, len(ws))


ARENA = int(opts.get('arena', '0xCD700000'), 0)          # gevg-dma-pool tail (gevg_lab uses up to +0x7f2000 of 0xcd000000)
IN_Y = 0xBC000000           # h264-dma-pool tail, 3840x2160 NV12 test card (0xbdd800 B)
IN_C = IN_Y + 3840 * 2160
OUT_Y = int(opts.get('out', '0xDFE00000'), 0)          # LCH buffer region (do not run while z50play4k shows)
OUT_C = OUT_Y + 720 * 400
SW, SH, DW, DH = 3840, 2160, 720, 400


def card():
    m = Win(IN_Y, 0xbdd800)
    row = bytearray(SW)
    for x in range(SW):
        row[x] = 235 if x % 960 < 16 else 40 + (x // 240) * 12      # 16 bars, white line every 4th
    white = bytes([235]) * SW
    row = bytes(row)
    for y in range(SH):
        m.b[y * SW:(y + 1) * SW] = white if 1040 <= y < 1120 else row
    crow = bytearray(SW)
    for x in range(0, SW, 2):
        crow[x], crow[x + 1] = (100, 200) if x < SW // 2 else (200, 100)
    crow = bytes(crow)
    for y in range(SH // 2):
        o = SW * SH + y * SW
        m.b[o:o + SW] = crow


def fill_out(y=16, c=128):
    m = Win(OUT_Y, DW * DH * 3 // 2)
    m.b[:DW * DH] = bytes([y]) * (DW * DH)
    m.b[DW * DH:] = bytes([c]) * (DW * DH // 2)


def analyse_out():
    m = Win(OUT_Y, DW * DH * 3 // 2)
    b = bytes(m.b)
    row = b[100 * DW:101 * DW]
    edges = [x for x in range(1, DW) if abs(row[x] - row[x - 1]) > 4]
    print('out row100 first px:', list(row[:12]), 'edges(%d):' % len(edges), edges[:40])
    col = [b[y * DW + 300] for y in range(0, DH, 20)]
    print('out col300 every 20 rows:', col)
    c = b[DW * DH:]
    print('out C row50 L/R:', list(c[50 * DW + 100:50 * DW + 104]), list(c[50 * DW + 600:50 * DW + 604]))
    print('out untouched Y bytes(=16):', b[:DW * DH].count(16), 'C(=128):', c.count(128))


def win_set(iip, n, y, c, pitch, w, h, outbit):
    o = 0x400 + 0x40 * n
    iip.wr(o + 0x04, 0x00010000)
    iip.wr(o + 0x10, pitch)
    iip.wr(o + 0x14, pitch)
    iip.wr(o + 0x20, (h << 16) | w)
    iip.wr(o + 0x24, y)
    iip.wr(o + 0x28, c)
    iip.wr(o + 0x00, 0x09000201)          # stock: both window 8 (in) and 1 (out) read 0x09000201
    iip.wr(0x2c, n)                       # PFTREWT commit (FUN_1018d1de), then >= 8 timer ticks
    time.sleep(0.0005)


def run():
    power_on()
    iip = Win(0x20100000, 0x3000)
    print('step IIP read')
    print('IIP before:'); dump(iip)
    if opts.get('reset', '1') == '1' or iip.rd(0x00) & 1:   # IZACTL0 pulse (Linux finds it at 1)
        iip.wr(0x00, 1)
        for _ in range(3):
            iip.rd(0x00)
        iip.wr(0x00, 0)
        for _ in range(3):
            iip.rd(0x00)
        print('IZACTL0 -> %08x  ctl1=%08x' % (iip.rd(0x00), iip.rd(0x04)))
    lists = {}
    a = Win(ARENA, 0x2000)
    pos = [0]

    def put(name, ws):
        addr = ARENA + pos[0]
        for k, v in enumerate(ws):
            a.wr(pos[0] + 4 * k, v)
        pos[0] = (pos[0] + 4 * len(ws) + 0x7f) & ~0x7f
        lists[name] = addr
        return addr

    ty = put('scaleY', SCALE)
    tc = put('scaleC', SCALE)
    for name, ws in (('ld', LD), ('rszY', L((RSZ % '01000012').replace('TBL', '%08x' % ty))),
                     ('rszC', L((RSZ % '11000012').replace('TBL', '%08x' % tc))),
                     ('outY', L(OUT % '11400000')), ('outC', L(OUT % '00500000')),
                     ('colY', COL), ('colC', COL)):
        check_list(ws, name)
        put(name, ws)
    print('lists:', ' '.join('%s=%08x' % kv for kv in lists.items()))
    if opts.get('card', '1') == '1':
        t = time.time(); card(); print('card %.2f s' % (time.time() - t))
    fill_out()
    # global config as seen while stock plays (PIR00 snapshot 1, idle between frames)
    if opts.get('cfg', '1') == '1':
        for o, v in ((0x0c, 1), (0x30, 0x1000), (0x34, 0x1000), (0x38, 0xa7f80)):
            iip.wr(o, v)
    if opts.get('axi', '1') == '1':     # AXI master ctl: Linux reset 01000100, stock playing 0 (0x130 = 0x100 in both)
        for o in range(0xf4, 0x130, 4):
            iip.wr(o, 0)
        print('AXI ctl 0f4..12c:', ' '.join('%x' % iip.rd(o) for o in range(0xf4, 0x134, 4)))
    print('step tables')
    if opts.get('tbl', '1') == '1':     # PIR01 (stock playing): 13-field table @+0x2820 and line table @+0x2900,
        for o, v in ((0x2820, 0x01000000), (0x2824, 0x03000200), (0x2828, 0x01100010), (0x282c, 0x01010001),
                     (0x2830, 0x01110011), (0x2834, 0x01210021), (0x2838, 0x00000002),
                     (0x2910, 0x00180780), (0x2920, 0x00200f00)):   # committed by +0x2800 = 1 (FUN_1018caf6/cc56)
            iip.wr(o, v)
        iip.wr(0x2800, 1)
        print('tbl 2820:', ' '.join('%08x' % iip.rd(o) for o in range(0x2820, 0x283c, 4)),
              '2910=%08x 2920=%08x 2800=%08x' % (iip.rd(0x2910), iip.rd(0x2920), iip.rd(0x2800)))
    win_set(iip, 8, IN_Y, IN_C, SW, SW, SH, 0)
    win_set(iip, 1, OUT_Y, OUT_C, DW, DW, DH, 1)
    units = (('ld', 0x23), ('rszY', 0x29), ('rszC', 0x2a), ('colY', 0x48), ('colC', 0x49),
             ('outY', 0x35), ('outC', 0x36))
    for name, uid in units:
        iip.wr(blk(uid) + 0x10, lists[name])
    for o in (0x18, 0x1c, 0x20):
        iip.wr(o, 0xffffffff)
    if opts.get('usr', '1') == '1':      # Im_IIP_Init_Unit: UNITSR (+0x14) 1 -> 0 while SWTRG == 2
        for name, uid in units:
            b = blk(uid)
            if (iip.rd(b) & 3) == 2:
                iip.wr(b + 0x14, 1)
                for _ in range(3):
                    iip.rd(0x00)
                iip.wr(b + 0x14, 0)
                for _ in range(3):
                    iip.rd(0x00)
    if opts.get('aces', '1') == '1':     # LinkStart_SWTRG when TRG == 2: PDCCTL FLHALL, ACESEN0 |= 0x31, 1 us
        for o in (0x30, 0x34, 0x38):
            iip.wr(o, iip.rd(o) | 1)
        iip.wr(0x14c, iip.rd(0x14c) | 0x31)
        time.sleep(0.001)
        print('PDCCTL %08x %08x %08x ACESEN0 %08x' % (iip.rd(0x30), iip.rd(0x34), iip.rd(0x38), iip.rd(0x14c)))
    print('step TRG')
    st0 = iip.rd(0x04)
    if (st0 & 3) != 3 and opts.get('trg', '1') == '1':
        iip.wr(0x04, (st0 & ~3) | 1)
    if opts.get('trg8', '0') == '1':
        iip.wr(0x08, (iip.rd(0x08) & ~3) | 1)
    print('IZACTL1 %08x -> %08x  +08=%08x' % (st0, iip.rd(0x04), iip.rd(0x08)))
    order = opts.get('order', 'out')       # out: outputs first (SL before AFN, as M10V)
    seq = list(reversed(units)) if order == 'out' else list(units)
    if 'only' in opts:
        keep = opts['only'].split(',')
        seq = [x for x in seq if x[0] in keep]
    print('step SWTRG', [x[0] for x in seq])
    t0 = time.time()
    for name, uid in seq:
        iip.wr(blk(uid), 1)
    print('units right after SWTRG:', ' '.join('%s=%x' % (n, iip.rd(blk(u))) for n, u in seq))
    seen = []
    while time.time() - t0 < float(opts.get('wait', '1.0')):
        s = (iip.rd(0x18), iip.rd(0x1c), iip.rd(0x20), iip.rd(0x04),
             tuple(iip.rd(blk(u)) for _, u in units))
        if not seen or seen[-1][1] != s:
            seen.append((time.time() - t0, s))
        if all((v & 3) != 3 for v in s[4]) and time.time() - t0 > 0.005:
            break
    for t, s in seen[:20]:
        print('%7.2f ms  st18=%08x st1c=%08x st20=%08x ctl1=%08x units=%s' % (
            t * 1000, s[0], s[1], s[2], s[3], ' '.join('%x' % v for v in s[4])))
    print('IIP after:'); dump(iip)
    analyse_out()
    hold = float(opts.get('hold', '0'))
    if hold:
        show(hold)
    if opts.get('keep', '0') != '1':
        print('step stop+off')
        iip.wr(0x04, iip.rd(0x04) & ~3)
        power_off()


def show(hold):
    LCH = Win(0x20144000, 0x1000)
    GR0 = Win(0x20146000, 0x1000)
    save = [0x200, 0x204, 0x210, 0x220, 0x240, 0x250, 0x400, 0x404, 0x408]
    saved = {o: LCH.rd(o) for o in save}
    alp = GR0.rd(0x880)
    try:
        LCH.wr(0x240, DW); LCH.wr(0x250, DW)
        LCH.wr(0x204, (DH << 16) | DW)
        LCH.wr(0x400, 0); LCH.wr(0x404, 0x0101); LCH.wr(0x408, 0x0101)
        LCH.wr(0x210, OUT_Y); LCH.wr(0x220, OUT_C)
        LCH.wr(0x200, (saved[0x200] & ~0x1f) | 4)
        GR0.wr(0x880, 0)
        time.sleep(hold)
    finally:
        GR0.wr(0x880, alp)
        for o in save:
            LCH.wr(o, saved[o])


if test == 'status':
    status()
elif test == 'on':
    power_on()
elif test == 'off':
    power_off()
elif test == 'dump':
    power_on()
    dump(Win(0x20100000, 0x3000))
    if opts.get('keep', '0') != '1':
        power_off()
elif test == 'run':
    run()
else:
    sys.exit('unknown test ' + test)
