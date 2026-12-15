#!/usr/bin/env python3
# GEVG (0x20180000) userspace lab for Nikon Z50 linux3.
# Runs as root inside the desktop chroot (/run/z50-x/root) via /dev/mem.
# Mirrors kernel gevg_acquire()/gevg_release()/z50_gevg_submit() exactly,
# builds command lists in the free tail of gevg_pool (0xCD000000 + 5..8 MiB)
# and verifies results by reading the target memory, not the busy bit.
#
# usage: gevg_lab.py <test> [options]
#   fill      solid fill into private YYUV 720x480 surface
#   tex       NV12 720x480 test pattern -> private YYUV surface (identity)
#   lcdfill   solid fill straight into LCD scanout 0xdfc00000
#   lcdtex    NV12 test pattern -> LCD
#   lcdbank   decoder bank (default y=0xb1000000) 3840x2160 NV12 -> LCD 720x405
# options: no40 no63 p65=0x100 fmt156=0x105 tflags=0x101 a8 wait=ms

import mmap, os, struct, sys, time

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

ARENA = 0xCD000000
SCRATCH = ARENA + 0x400000
TEX = ARENA + 0x500000          # 720x480 NV12 test texture (Y + UV)
PRIV = ARENA + 0x600000         # private 720x480 YYUV target
LISTS = ARENA + 0x700000        # ch0 at +0, ch1 at +0x1000
LCD = 0xDFC00000

opts = dict(a.split('=', 1) if '=' in a else (a, '1') for a in sys.argv[2:])
test = sys.argv[1] if len(sys.argv) > 1 else 'fill'

def REG(first, n, lanes=0xf):
    return (first << 16) | (lanes << 12) | ((n - 1) << 3) | 6 if n > 1 else (first << 16) | (lanes << 12) | 4
def DATA(n):
    return 2 | ((n - 1) << 3)
ONE = 0x3f800000

def f24(x):
    if x == 0:
        return 0
    s = 0
    if x < 0:
        s, x = 1 << 23, -x
    e = 63
    while x >= 2.0:
        x /= 2; e += 1
    while x < 1.0:
        x *= 2; e -= 1
    return s | (e << 16) | (int(round((x - 1.0) * 65536)) & 0xffff)

def path_list(dw, dh, x0, y0, x1, y1):
    dims = ((dh * 4) << 16) | (dw * 4)
    L = [REG(0x41, 9), ONE, 0, 0, 0, ONE, 0, 0, 0, ONE]
    L += [REG(0x65, 1), int(opts.get('p65', '0x2100'), 0)]
    L += [REG(3, 1), 5, REG(5, 1), 8]
    if 'no63' not in opts:
        L += [REG(0x63, 1), 5]
    L += [REG(0x5e, 2), ONE, 0]
    if 'no40' not in opts:
        L += [REG(0x40, 1), dims]
    L += [REG(0x80, 5), SCRATCH, 0, 0x10, dims, 0]
    L += [REG(6, 1), 1, DATA(2), 0x04040402, 0,
          0x10000 | DATA(8), x0, y0, x1, y0, x1, y1, x0, y1,
          REG(0x85, 1), 0x00010085]
    if len(L) & 1:
        L.append(0)
    return L

def draw_list(dst, dw, dh, dfmt, mode, color=0, tex=None):
    dims = ((dh * 4) << 16) | (dw * 4)
    L = [REG(0x1a2, 3), dfmt, (dh << 16) | dw, dst, REG(0x1a5, 1), 1,
         REG(0x1a7, 1), int(opts.get('tflags', '0x101'), 0),
         REG(0xc0, 2), (dw - 1) << 16, (dh - 1) << 16]
    if tex:
        ty, tuv, tw, th, fmt, rx, ry, rw, rh = tex
        m = [f24(1.0 / rw), 0, f24(-rx / rw), 0, f24(1.0 / rh), f24(-ry / rh), 0, 0, 0x003f0000]
        L += [REG(0x10c, 9, 0x7)] + m + [REG(0x115, 1), 0x01000000]
        L += [REG(0x158, 1), (tw << 16) | th, REG(0x152, 1), (tw << 16) | th,
              REG(0x156, 1), fmt, REG(0x140, 1), 0x00210002, REG(0x14d, 1), 0,
              REG(0x155, 1), ty]
        if fmt in (0x105, 0x107):
            L += [REG(0x15a, 1), tuv]
        L += [REG(0x153, 1), 1, REG(0x143, 1), 1]
    L += [REG(0x184, 3), mode, color, 0, REG(0x1a0, 1), 0]
    L += [REG(0xa0, 6), SCRATCH, 0, 0x10, dims, 0, 2,
          REG(0xa6, 1), 0x00010085, REG(0x1a6, 1), 1, REG(0x08, 1), 1]
    if len(L) & 1:
        L.append(0)
    return L

clk = Win(0x04280084, 4)
res = Win(0x04281000, 0x300)
arena = Win(ARENA, 0x800000)

def acquire():
    c, r = clk.rd(0), res.rd(0x38)
    if not (c & (1 << 28)) or (r & 0xb00) != 0xb00:
        sys.exit('GEVG not parked (clk=%#x res38=%#x): kernel or other user holds it' % (c, r))
    clk.wr(0, clk.rd(0) & ~(1 << 28))
    for b in (0x100, 0x200, 0x800):
        res.wr(0x238, b)
    t = time.time()
    while res.rd(0x38) & 0xb00:
        if time.time() - t > 0.05:
            sys.exit('acquire timeout res38=%#x' % res.rd(0x38))
    if clk.rd(0) & (1 << 28):
        sys.exit('clock gate did not open')

def release():
    for b in (0x100, 0x200, 0x800):
        res.wr(0x138, b)
    clk.wr(0, clk.rd(0) | (1 << 28))
    t = time.time()
    while (res.rd(0x38) & 0xb00) != 0xb00:
        if time.time() - t > 0.05:
            print('release timeout res38=%#x' % res.rd(0x38)); return

def put_words(phys, words):
    o = phys - ARENA
    arena.m[o:o + 4 * len(words)] = struct.pack('<%dI' % len(words), *words)

def make_nv12(phys, w, h):
    o = phys - ARENA
    y = bytearray()
    for row in range(h):
        y += bytes(((x * 255) // w) & 0xff for x in range(0, w, 1)) if row < h // 2 else bytes([235 if (x // 90) & 1 else 16 for x in range(w)])
    uv = bytearray()
    bars = [(90, 240), (54, 34), (240, 110), (128, 128)]
    for row in range(h // 2):
        line = bytearray()
        for x in range(0, w, 2):
            u, v = bars[(x * 4) // w]
            line += bytes((u, v))
        uv += line
    arena.m[o:o + len(y)] = bytes(y)
    arena.m[o + w * h:o + w * h + len(uv)] = bytes(uv)

def run(path, draw, target_win, toff, tbytes, label):
    put_words(LISTS, path)
    put_words(LISTS + 0x1000, draw)
    before = bytes(target_win.m[toff:toff + tbytes])
    acquire()
    eng = Win(0x20180000, 0x1300)
    s0 = (eng.rd(0x58), eng.rd(0x1020), eng.rd(0x0c18), eng.rd(0x1c))
    if s0[0] & (1 << 26):
        release(); sys.exit('engine busy before submit %#x' % s0[0])
    eng.wr(0x1214, 0x0100ffff)
    eng.wr(0x1298, 0)
    t0 = time.perf_counter()
    for i, (addr, n) in enumerate(((LISTS, len(path) * 4), (LISTS + 0x1000, len(draw) * 4))):
        port = 0x10d0 + 16 * i
        eng.wr(port + 4, addr)
        eng.wr(port + 12, n // 8)
        eng.wr(port, 1)
    trace, last = [], None
    deadline = t0 + int(opts.get('wait', '300')) / 1000.0
    while time.perf_counter() < deadline:
        st = (eng.rd(0x58) >> 26 & 1, eng.rd(0x1020), eng.rd(0x0c18), eng.rd(0x1c))
        if st != last:
            trace.append(('%.0fus' % ((time.perf_counter() - t0) * 1e6),) + tuple('%#x' % v for v in st))
            last = st
    after_regs = (eng.rd(0x58), eng.rd(0x1020), eng.rd(0x0c18), eng.rd(0x1c))
    eng.wr(0x1020, 0)
    release()
    after = bytes(target_win.m[toff:toff + tbytes])
    changed = sum(1 for a, b in zip(before[::64], after[::64]) if a != b)
    print('[%s] pre58/1020/c18/1c=%s post=%s' % (label, ['%#x' % v for v in s0], ['%#x' % v for v in after_regs]))
    print('  trace(busy,1020,c18,1c):', trace[:12])
    print('  target sampled bytes changed: %d of %d' % (changed, len(before[::64])))
    mid = toff + (tbytes // 2 // 1440) * 1440 + 720
    print('  mid-row sample:', target_win.m[mid:mid + 16].hex())

def stock_job(scratch, mask, target):
    # Exact copy of kernel z50_gevg_stock_job() (C2.60 GV02, proven on HW in r104/diag-17).
    path = [0x0041f046, 0x3f800000, 0, 0, 0, 0xbf800000, 0, 0x441c8000, 0x439a0000, 0x3f800000,
            0x00653004, 0x00002100, 0x0003f004, 5, 0x0005f004, 0x80000005, 0x0063f004, 5,
            0x005ef004, 0x3f800000, 0x005ff004, 0, 0x0040f004, 0x07800b40, 0x0080f026,
            scratch, 0, 0x10, 0x07800b40, 0, 0x0006f004, 1, 0x0000000a, 0x07090702, 0,
            0x00010022, 0, 0, 0x48, 0x24, 0xffffffb8, 0x0085f004, 0x00010085, 0]
    draw = [0x01a3f004, 0x01e002d0, 0x00c0f00e, 0x02cf0000, 0x01df0000,
            0x010c7046, 0x0038999a, 0, 0x00c1f4cd, 0, 0x00b9999a, 0x0041eccd, 0, 0, 0x003f0000,
            0x0158f004, 0x00500028, 0x01567004, 0x001b0018, 0x0152f004, 0x00500028,
            0x01401004, 2, 0x014df004, 0, 0x014df004, 0, 0x01404004, 0x00210000, 0x0155f004,
            mask, 0x01a04004, 0x00010000, 0x01841004, 8, 0x01401004, 2, 0x014df004, 0,
            0x014df004, 0, 0x01402004, 0, 0x014df004, 0, 0x014df004, 0, 0x0115c004, 0x01000000,
            0x0185f004, 0xffffffff, 0x01aa1004, 0, 0x01841004, 0xe, 0x01863004, 0x108,
            0x01842004, 0, 0x01a02004, 0, 0x01a29004, 0, 0x01a4f004, target,
            0x01a51004, 1, 0x01a74004, 0, 0x01158004, 0x01000000, 0x01531004, 1,
            0x01431004, 1, 0x00a0f02e, scratch, 0, 0x10, 0x07800b40, 0, 2,
            0x00a6f004, 0x00010085, 0x01a61004, 1, 0x00081004, 1, 0, 0]
    return path, draw

W, H = 720, 480
if test == 'status':
    print('clk 0x04280084=%#x res38=%#x (parked when bit28 set and res38&0xb00==0xb00)' % (clk.rd(0), res.rd(0x38)))
    sys.exit(0)
if test == 'recover':
    acquire()
    eng = Win(0x20180000, 0x1300)
    print('before: 58=%#x 1020=%#x c18=%#x 1c=%#x 1214=%#x' % (eng.rd(0x58), eng.rd(0x1020), eng.rd(0xc18), eng.rd(0x1c), eng.rd(0x1214)))
    eng.wr(0x1214, int(opts.get('val', '0x1000000'), 0))
    t = time.time()
    while time.time() - t < 0.2:
        pass
    print('after : 58=%#x 1020=%#x c18=%#x 1c=%#x 1214=%#x' % (eng.rd(0x58), eng.rd(0x1020), eng.rd(0xc18), eng.rd(0x1c), eng.rd(0x1214)))
    eng.wr(0x1020, 0)
    release()
    sys.exit(0)
if test == 'nudge':
    p = [REG(0x85, 1), 0x00010085, 0, 0, 0, 0, 0, 0]
    d = [REG(0x08, 1), 1]
    run(p, d, arena, 0, 64, 'nudge')
    sys.exit(0)
if test == 'regs':
    acquire()
    eng = Win(0x20180000, 0x1300)
    for o in (0x0, 0x4, 0x8, 0xc, 0x10, 0x14, 0x18, 0x1c, 0x20, 0x50, 0x54, 0x58, 0x5c, 0x60, 0xc00, 0xc04, 0xc10, 0xc14, 0xc18, 0x1000, 0x1004, 0x1010, 0x1020, 0x1024, 0x10d0, 0x10d4, 0x10d8, 0x10dc, 0x10e0, 0x10e4, 0x10e8, 0x10ec, 0x1200, 0x1204, 0x1210, 0x1214, 0x1290, 0x1298):
        print('%04x=%08x' % (o, eng.rd(o)), end='  ')
    print()
    release()
    sys.exit(0)
if test == 'stock':
    tgt_phys, mask_phys = ARENA + 0x500000, ARENA + 0x680000
    o = tgt_phys - ARENA
    arena.m[o:o + W * H * 4] = b'\x56' * (W * H * 4)
    arena.m[mask_phys - ARENA:mask_phys - ARENA + 80 * 40] = b'\xff' * (80 * 40)
    p, d = stock_job(SCRATCH, mask_phys, tgt_phys)
    run(p, d, arena, o, W * H * 4, 'stock')
    px = o + (290 * 720 + 650) * 4
    print('  expected white rect pixel (650,290):', arena.m[px:px + 8].hex())
    sys.exit(0)
if test in ('fill', 'tex'):
    arena.m[PRIV - ARENA:PRIV - ARENA + W * H * 2] = b'\x56' * (W * H * 2)
    tgt, toff = arena, PRIV - ARENA
    dst = PRIV
else:
    tgt, toff, dst = Win(LCD, W * H * 2), 0, LCD

if test in ('fill', 'lcdfill'):
    run(path_list(W, H, 0, 0, W, H), draw_list(dst, W, H, 0x106, 8, 0xff2080e0), tgt, toff, W * H * 2, test)
elif test in ('tex', 'lcdtex'):
    make_nv12(TEX, W, H)
    fmt = int(opts.get('fmt156', '0x105'), 0)
    run(path_list(W, H, 0, 0, W, H),
        draw_list(dst, W, H, 0x106, 2, 0, (TEX, TEX + W * H, W, H, fmt, 0, 0, W, H)), tgt, toff, W * H * 2, test)
elif test == 'lcdbank':
    y = int(opts.get('y', '0xb1000000'), 0)
    c = int(opts.get('c', hex(y + 3840 * 2160)), 0)
    fmt = int(opts.get('fmt156', '0x105'), 0)
    run(path_list(W, H, 0, 37, W, 442),
        draw_list(LCD, W, H, 0x106, 2, 0, (y, c, 3840, 2160, fmt, 0, 37, W, 405)), tgt, toff, W * H * 2, test)
else:
    sys.exit('unknown test ' + test)
