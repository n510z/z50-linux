#!/usr/bin/env python3
# GEVG (0x20180000) userspace lab for Nikon Z50 linux3, v2.
# Runs as root inside the desktop chroot (/run/z50-x/root) through /dev/mem:
#   mknod /run/z50-x/root/tmp/mem c 1 1
#   Z50MEM=/tmp/mem chroot /run/z50-x/root /usr/bin/python3 /tmp/gevg_lab.py <test> [k=v ...]
#
# Every command list is DERIVED FROM THE STOCK C2.60 GV02 SEQUENCE (runs/gevg-stock/GV02CMD.BIN,
# kernel z50_gevg_stock_job()). Hand-made lists hung the GEVG command processor until reboot
# (wrong path datatype in reg 0x05, no reg 0x40). Completion = reg 0x1020 becomes 1, not 0x58.
#
# tests:
#   status                  clock/resource state only (never touches GEVG MMIO)
#   regs                    dump GEVG control registers
#   stock                   exact stock mask job -> private RGBA (proven on HW)
#   mask dst=priv|lcd       stock mask job, YUV 0x106 target (priv buffer or LCD 0xdfc00000)
#   nv12 dst=priv|lcd       720x480 NV12 test pattern, full screen, texture 0x1b0105
#   bank [y=.. c=..]        decoder bank 3840x2160 NV12 -> LCD letterbox 720x405 @ y=37
# options: tflags=0x101 (0x1a7 for YUV target), fmt=0x1b0105, wait=ms, n=repeat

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
SCRATCH = ARENA + 0x000000  # stock uses two scratch buffers ~2.2 MiB apart (ce6c3f70 / ce4a7f50)
SCRATCH2 = ARENA + 0x240000
TEX = ARENA + 0x480000      # 720x480 NV12 test texture / RGBA private target for 'stock'
MASK = ARENA + 0x680000     # 80x40 A8 mask
PRIV = ARENA + 0x690000     # private 720x480 YYUV target (691200 B)
LISTS = ARENA + 0x7f0000    # ch0 at +0, ch1 at +0x1000
DUMMY = ARENA + 0x740000    # 720x480 NV16 sink for the two-pass NV12 draw (PRIV ends at +0x738c00)
LCD = 0xDFC00000
W, H = 720, 480
DIMS = ((H * 4) << 16) | (W * 4)   # 0x07800b40
KEY = 0x00010085

opts = dict(a.split('=', 1) if '=' in a else (a, '1') for a in sys.argv[2:])
test = sys.argv[1] if len(sys.argv) > 1 else 'status'


def hdr(reg, n=1, lanes=0xf):
    return (reg << 16) | (lanes << 12) | ((n - 1) << 3) | (6 if n > 1 else 4)


def f32(x):
    return struct.unpack('<I', struct.pack('<f', x))[0]


def f24(x):
    if x == 0:
        return 0
    s = 0
    if x < 0:
        s, x = 1 << 23, -x
    e = 63
    while x >= 2.0:
        x /= 2
        e += 1
    while x < 1.0:
        x *= 2
        e -= 1
    return s | (e << 16) | (int(round((x - 1.0) * 65536)) & 0xffff)


def path_rect(x0, y0, w, h):
    """Stock GV02 path: inline int32 coords (reg5 datatype 2), MOVE, HLINE+, VLINE+, HLINE+, CLOSE."""
    return [hdr(0x41, 9), f32(1.0), 0, 0, 0, f32(1.0), 0, f32(x0), f32(y0), f32(1.0),
            hdr(0x65, 1, 0x3), 0x2100, hdr(3), 5, hdr(5), 0x80000005, hdr(0x63), 5,
            hdr(0x5e), f32(1.0), hdr(0x5f), 0, hdr(0x40), DIMS,
            hdr(0x80, 5), SCRATCH, 0, 0x10, DIMS, 0,
            hdr(6), 1, 0x0000000a, 0x07090702, 0,
            0x00010022, 0, 0, w, h, (-w) & 0xffffffff,
            hdr(0x85), KEY, 0]


def draw_tex(target, tfmt, tex, tw, th, tfmt156, mat, uv=0, tflags=None):
    """Stock GV02 textured draw sequence (mode 8 -> 14, colour ffffffff)."""
    L = [hdr(0x1a3), (H << 16) | W, hdr(0xc0, 2), (W - 1) << 16, (H - 1) << 16,
         hdr(0x10c, 9, 0x7)] + mat + [
        hdr(0x158), (tw << 16) | th, hdr(0x156, 1, 0x7), tfmt156, hdr(0x152), (tw << 16) | th,
        hdr(0x140, 1, 1), 2, hdr(0x14d), 0, hdr(0x14d), 0, hdr(0x140, 1, 4), 0x00210000,
        hdr(0x155), tex]
    if uv:
        L += [hdr(0x15a), uv]
    L += [hdr(0x1a0, 1, 4), 0x00010000, hdr(0x184, 1, 1), 8,
          hdr(0x140, 1, 1), 2, hdr(0x14d), 0, hdr(0x14d), 0, hdr(0x140, 1, 2), 0,
          hdr(0x14d), 0, hdr(0x14d), 0, hdr(0x115, 1, 0xc), 0x01000000,
          hdr(0x185), 0xffffffff, hdr(0x1aa, 1, 1), 0, hdr(0x184, 1, 1), 0xe,
          hdr(0x186, 1, 3), 0x108, hdr(0x184, 1, 2), 0, hdr(0x1a0, 1, 2), 0]
    L += [hdr(0x1a2, 1, 0x9 if tfmt == 0 else 0xf), tfmt, hdr(0x1a4), target, hdr(0x1a5, 1, 1), 1]
    if tflags is None:
        L += [hdr(0x1a7, 1, 4), 0]
    else:
        L += [hdr(0x1a7), tflags]
    for spec in filter(None, opts.get('extra', '').split(',')):
        # extra=reg:lanes:val,...  (hex) appended after the target setup
        r_, l_, v_ = (int(s, 16) for s in spec.split(':'))
        L += [hdr(r_, 1, l_), v_]
    L += [hdr(0x115, 1, 8), 0x01000000, hdr(0x153, 1, 1), 1, hdr(0x143, 1, 1), 1,
          hdr(0xa0, 6), SCRATCH, 0, 0x10, DIMS, 0, 2,
          hdr(0xa6), KEY, hdr(0x1a6, 1, 1), 1, hdr(0x08, 1, 1), 1]
    if len(L) & 1:
        L += [0]
    return L


def tex_matrix(rx, ry, rw, rh):
    # dst pixel -> normalized texture coords (verified against stock matrices)
    return [f24(1.0 / rw), 0, f24(-rx / rw), 0, f24(1.0 / rh), f24(-ry / rh), 0, 0, 0x003f0000]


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


def release():
    for b in (0x100, 0x200, 0x800):
        res.wr(0x138, b)
    clk.wr(0, clk.rd(0) | (1 << 28))
    t = time.time()
    while (res.rd(0x38) & 0xb00) != 0xb00:
        if time.time() - t > 0.05:
            print('release timeout res38=%#x' % res.rd(0x38))
            return


def put_words(phys, words):
    o = phys - ARENA
    arena.m[o:o + 4 * len(words)] = struct.pack('<%dI' % len(words), *[x & 0xffffffff for x in words])


def run(path, draw, label, probe=None):
    """probe = (Win, offset, length) region checked for changes."""
    if 'dumplists' in opts:
        # dry run: write the lists only (compare with z50play4k -dumplists), no GPU access
        for j, L in enumerate((path, draw)):
            open('%s/lab_%s_ch%d.bin' % (opts['dumplists'], label, j), 'wb').write(
                struct.pack('<%dI' % len(L), *[x & 0xffffffff for x in L]))
        print('[%s] dumped' % label)
        return True
    put_words(LISTS, path)
    put_words(LISTS + 0x1000, draw)
    before = bytes(probe[0].m[probe[1]:probe[1] + probe[2]]) if probe else b''
    acquire()
    eng = Win(0x20180000, 0x1300)
    s0 = eng.rd(0x58)
    if s0 & ((1 << 26) | (1 << 20)):
        release()
        sys.exit('engine not idle before submit (0x58=%#x) - GEVG hung, reboot needed' % s0)
    eng.wr(0x1020, 0)
    eng.wr(0x1214, 0x0100ffff)
    eng.wr(0x1298, 0)
    t0 = time.perf_counter()
    for i, (addr, n) in enumerate(((LISTS, len(path) * 4), (LISTS + 0x1000, len(draw) * 4))):
        port = 0x10d0 + 16 * i
        eng.wr(port + 4, addr)
        eng.wr(port + 12, n // 8)
        eng.wr(port, 1)
    done_us = None
    deadline = t0 + int(opts.get('wait', '500')) / 1000.0
    while time.perf_counter() < deadline:
        if eng.rd(0x1020) & 1:
            done_us = (time.perf_counter() - t0) * 1e6
            break
    post = (eng.rd(0x58), eng.rd(0x1020))
    eng.wr(0x1020, 0)
    release()
    changed = -1
    if probe:
        after = bytes(probe[0].m[probe[1]:probe[1] + probe[2]])
        changed = sum(1 for a, b in zip(before[::16], after[::16]) if a != b)
    ok = done_us is not None and not (post[0] & (1 << 20))
    print('[%s] %s done=%s 0x58=%#x changed16=%d' % (
        label, 'OK' if ok else 'FAIL', ('%.0fus' % done_us) if done_us else 'no', post[0], changed))
    return ok


def make_nv12(phys, w, h):
    o = phys - ARENA
    y = bytearray(w * h)
    for row in range(h):
        base = row * w
        if row < h // 2:
            y[base:base + w] = bytes((x * 219) // w + 16 for x in range(w))
        else:
            y[base:base + w] = bytes(235 if (x // 90) & 1 else 16 for x in range(w))
    bars = [(90, 240), (54, 34), (240, 110), (128, 128)]
    line = bytearray()
    for x in range(0, w, 2):
        u, v = bars[(x * 4) // w]
        line += bytes((u, v))
    arena.m[o:o + w * h] = bytes(y)
    arena.m[o + w * h:o + w * h + w * h // 2] = bytes(line) * (h // 2)


def target():
    if opts.get('dst', 'priv') == 'lcd':
        return LCD, (Win(LCD, W * H * 2), 0, W * H * 2)
    o = PRIV - ARENA
    arena.m[o:o + W * H * 2] = b'\x56' * (W * H * 2)
    return PRIV, (arena, o, W * H * 2)


tflags = int(opts['tflags'], 0) if 'tflags' in opts else None

if test == 'status':
    print('clk 0x04280084=%#x res38=%#x (parked: bit28 set and res38&0xb00==0xb00)' % (clk.rd(0), res.rd(0x38)))
elif test == 'regs':
    acquire()
    eng = Win(0x20180000, 0x1300)
    print(' '.join('%04x=%08x' % (o, eng.rd(o)) for o in
                   (0x0, 0x10, 0x14, 0x18, 0x1c, 0x58, 0xc18, 0x1020, 0x10d4, 0x10dc, 0x10e4, 0x10ec, 0x1214)))
    release()
elif test == 'stock':
    o = TEX - ARENA
    arena.m[o:o + W * H * 4] = b'\x56' * (W * H * 4)
    arena.m[MASK - ARENA:MASK - ARENA + 3200] = b'\xff' * 3200
    # exact proven C2.60 GV02 path (y-flip matrix 625,308)
    path = [0x0041f046, 0x3f800000, 0, 0, 0, 0xbf800000, 0, 0x441c8000, 0x439a0000, 0x3f800000,
            0x00653004, 0x00002100, 0x0003f004, 5, 0x0005f004, 0x80000005, 0x0063f004, 5,
            0x005ef004, 0x3f800000, 0x005ff004, 0, 0x0040f004, DIMS, 0x0080f026,
            SCRATCH, 0, 0x10, DIMS, 0, 0x0006f004, 1, 0x0000000a, 0x07090702, 0,
            0x00010022, 0, 0, 0x48, 0x24, 0xffffffb8, 0x0085f004, KEY, 0]
    mat = [0x0038999a, 0, 0x00c1f4cd, 0, 0x00b9999a, 0x0041eccd, 0, 0, 0x003f0000]
    draw = draw_tex(TEX, 0, MASK, 80, 40, 0x001b0018, mat)
    run(path, draw, 'stock', (arena, o, W * H * 4))
    px = o + (290 * W + 650) * 4
    print('  pixel(650,290) =', arena.m[px:px + 8].hex(), '(ffffffff expected)')
elif test == 'stockp':
    o = TEX - ARENA
    arena.m[o:o + W * H * 4] = b'\x56' * (W * H * 4)
    arena.m[MASK - ARENA:MASK - ARENA + 3200] = b'\xff' * 3200
    mat = [0x0038999a, 0, 0x00c1f4cd, 0, 0x00b9999a, 0x0041eccd, 0, 0, 0x003f0000]
    run(path_rect(625, 272, 72, 36), draw_tex(TEX, 0, MASK, 80, 40, 0x001b0018, mat), 'stockp', (arena, o, W * H * 4))
    px = o + (290 * W + 650) * 4
    print('  pixel(650,290) =', arena.m[px:px + 8].hex(), '(ffffffff expected)')
elif test == 'mask':
    dst, probe = target()
    arena.m[MASK - ARENA:MASK - ARENA + 3200] = b'\xff' * 3200
    path = path_rect(625, 272, 72, 36)
    mat = [0x0038999a, 0, 0x00c1f4cd, 0, 0x00b9999a, 0x0041eccd, 0, 0, 0x003f0000]
    run(path, draw_tex(dst, 0x106, MASK, 80, 40, 0x001b0018, mat, tflags=tflags), 'mask', probe)
    px = probe[1] + (290 * W + 650) * 2
    print('  yyuv(650,290) =', probe[0].m[px:px + 8].hex())
elif test == 'nv12':
    dst, probe = target()
    make_nv12(TEX, W, H)
    fmt = int(opts.get('fmt', '0x1b0105'), 0)
    for k in range(int(opts.get('n', '1'))):
        run(path_rect(0, 0, W, H),
            draw_tex(dst, 0x106, TEX, W, H, fmt, tex_matrix(0, 0, W, H), uv=TEX + W * H, tflags=tflags),
            'nv12', probe)
    for yy in (60, 360):
        px = probe[1] + (yy * W + 100) * 2
        print('  yyuv(100,%d) =' % yy, probe[0].m[px:px + 8].hex())
elif test == 'bank':
    y = int(opts.get('y', '0xb1000000'), 0)
    c = int(opts.get('c', hex(y + 3840 * 2160)), 0)
    fmt = int(opts.get('fmt', '0x1b0105'), 0)
    lcd = Win(LCD, W * H * 2)
    for k in range(int(opts.get('n', '1'))):
        run(path_rect(0, 37, W, 405),
            draw_tex(LCD, 0x106, y, 3840, 2160, fmt, tex_matrix(0, 37, W, 405), uv=c, tflags=tflags),
            'bank', (lcd, 0, W * H * 2))
elif test == 'replay':
    # Stock C2.60 movie-playback draw (GVR00 rec 105): two black bars + scaled YUV texture,
    # replayed word for word; only addresses, texture size and path scale are patched.
    # src=pat (720x480 NV12 pattern) | bank (decoder bank, y=/c=)   dst=priv (0x105 2-plane) | lcd (0x106)
    ch0 = list(struct.unpack('<162I', open(opts.get('ch0', '/tmp/video_ch0.bin'), 'rb').read()))
    ch1 = list(struct.unpack('<562I', open(opts.get('ch1', '/tmp/video_ch1.bin'), 'rb').read()))
    if opts.get('src', 'pat') == 'pat':
        make_nv12(TEX, W, H)
        ty, tc, tw, th = TEX, TEX + W * H, W, H
    else:
        ty = int(opts.get('y', '0xb1000000'), 0)
        tc = int(opts.get('c', hex(ty + 3840 * 2160)), 0)
        tw, th = int(opts.get('tw', '3840')), int(opts.get('th', '2160'))
    if opts.get('dst', 'priv') == 'lcd':
        dy, duv, dfmt = LCD, LCD + W * H, int(opts.get('dfmt', '0x106'), 0)
        probe = (Win(LCD, W * H * 2), 0, W * H * 2)
    elif opts.get('dst') == 'lch':
        # JDSDISP LCH layer (IFMT 0 = YCC422 semi-planar): LYSA0 / LCSA0, stride 720
        dy, duv, dfmt = int(opts.get('ly', '0xdfe00000'), 0), int(opts.get('lc', '0xdfe80000'), 0), 0x105
        lw = Win(dy, 0x80000 + W * H)
        probe = (lw, lw.off, W * H)
    else:
        o = PRIV - ARENA
        arena.m[o:o + W * H * 2] = b'\x56' * (W * H * 2)
        dy, duv, dfmt = PRIV, PRIV + W * H, int(opts.get('dfmt', '0x105'), 0)
        probe = (arena, o, W * H * 2)
    tfmt = int(opts.get('fmt', '0x1b000d'), 0)

    def walk(L, fn):
        i = 0
        while i < len(L):
            h = L[i]; i += 1
            if not h:
                continue
            op, cnt, reg = h & 7, ((h >> 3) & 255) + 1, h >> 16
            if op == 2:
                fn('DATA', i, cnt); i += cnt; continue
            for k in range(cnt):
                fn(reg + k if op == 6 else reg, i + k, 1)
            i += cnt
    m41 = []

    def patch0(reg, i, n):
        if reg == 0x80 and ch0[i] in (0xce6c3f70, 0xce4a7f50):
            ch0[i] = SCRATCH if ch0[i] == 0xce6c3f70 else SCRATCH2
        elif reg == 0x41:
            m41.append(i)
        elif reg in (0x40, 0x80 + 3) and ch0[i] == 0x07800b40 and opts.get('aa', '1') == '0':
            ch0[i] = 0x01e002d0
        elif reg == 'DATA' and n == 5 and ch0[i + 2] == 0x530:
            ch0[i + 2], ch0[i + 3], ch0[i + 4] = tw, th, (-tw) & 0xffffffff
    walk(ch0, patch0)
    # last 0x41 block (9 words) belongs to the video path: scale texture rect to 720x405
    base = m41[-1]
    ch0[base + 0] = f32(720.0 / tw)
    ch0[base + 4] = f32(-405.0 / th)

    def patch1(reg, i, n):
        v = ch1[i]
        if reg in (0x80, 0xa0) and v in (0xce6c3f70, 0xce4a7f50):
            ch1[i] = SCRATCH if v == 0xce6c3f70 else SCRATCH2
        elif reg == 0x1a4:
            ch1[i] = dy
        elif reg == 0x1b5:
            ch1[i] = duv
        elif reg == 0x1a2 and v == 0x105:
            ch1[i] = dfmt
        elif reg == 0x155:
            ch1[i] = ty
        elif reg == 0x15a:
            ch1[i] = tc
        elif reg in (0x158, 0x152) and v == 0x053002b0:
            ch1[i] = (tw << 16) | th
        elif reg == 0x156 and v == 0x001b000d:
            ch1[i] = tfmt
        elif reg in (0x153, 0x143) and v == 7 and 'filt' in opts:
            ch1[i] = int(opts['filt'], 0)
        elif reg == 0xa0 + 3 and v == 0x07800b40 and opts.get('aa', '1') == '0':
            ch1[i] = 0x01e002d0
        elif reg == 0x10c + 4 and v == 0x00b643a6 and opts.get('flip', '1') == '1':
            ch1[i] = f24(1.0 / 405)          # stock maps bottom-up (OpenVG); decoder frames are top-down
        elif reg == 0x10c + 5 and v == 0x003f1806 and opts.get('flip', '1') == '1':
            ch1[i] = f24(-38.0 / 405)
    walk(ch1, patch1)
    base0, base1 = list(ch0), list(ch1)

    def variant(y_, c_, w_, h_, dy_, duv_, band=None):
        # band=(r0, n): draw only output rows r0..r0+n (tex matrix + path scale/offset)
        # re-patch a copy of the replay lists by register (walk), not by neighbouring header word
        a, b = list(base0), list(base1)

        def pv(L):
            def fn(reg, i, n):
                if reg == 0x155:
                    L[i] = y_
                elif reg == 0x15a:
                    L[i] = c_
                elif reg in (0x158, 0x152) and L[i] == ((tw << 16) | th):
                    L[i] = (w_ << 16) | h_
                elif reg == 0x1a4:
                    L[i] = dy_
                elif reg == 0x1b5:
                    L[i] = duv_
                elif reg == 'DATA' and n == 5 and L[i] == 0 and L[i + 1] == 0 and L[i + 2] == tw \
                        and L[i + 3] == th and L[i + 4] == (-tw) & 0xffffffff:
                    L[i + 2], L[i + 3], L[i + 4] = w_, h_, (-w_) & 0xffffffff
                elif band and reg == 0x10c + 4 and L is b:
                    L[i] = f24(1.0 / band[1])
                elif band and reg == 0x10c + 5 and L is b:
                    L[i] = f24(-band[0] / band[1])
            return fn
        walk(a, pv(a))
        walk(b, pv(b))
        a[base + 0] = f32(720.0 / w_)
        a[base + 4] = f32(-405.0 / h_)
        if band:
            # 0x41 is column-major 3x3: [0]=sx [4]=sy [6]=tx [7]=ty; y-up (OpenVG), same space as 0x10c
            if a[base + 7] != 0x43dd7fff:
                sys.exit('0x41[7] is not ty=443: %#x' % a[base + 7])
            ext = band[2] if len(band) > 2 else 0.0   # extra path coverage upward (seam overlap), tex mapping unchanged
            a[base + 4] = f32(-(band[1] + ext) / h_)
            a[base + 7] = f32(band[0] + band[1] + ext)
        if opts.get('show', '0') == '1':
            diff = [(i, hex(base0[i]), hex(a[i])) for i in range(len(a)) if a[i] != base0[i]]
            diff += [('c1:%d' % i, hex(base1[i]), hex(b[i])) for i in range(len(b)) if b[i] != base1[i]]
            print('  variant', hex(y_), hex(c_), w_, h_, hex(dy_), hex(duv_), diff)
        return a, b
    for k in range(int(opts.get('n', '1'))):
        if 'band' in opts:
            # one luma band only: band=top|bottom (texture rows split in two halves)
            hh = th // 2
            # band origin is in GEVG y-up space: y=38 is the BOTTOM letterbox edge
            r0, ro = (0, 38.0 + 202.5) if opts['band'] == 'top' else (hh, 38.0)
            run(*variant(ty + r0 * tw, tc + (r0 // 2) * tw, tw, hh, dy, DUMMY + W * H, (ro, 202.5)),
                'band-' + opts['band'], probe)
        elif opts.get('nv12', '0') == '1' and opts.get('split', '0') == '1':
            # 3 passes: luma top half, luma bottom half (each texture < 4 MiB), chroma plane
            t0 = time.perf_counter()
            hh = th // 2
            ok = run(*variant(ty, tc, tw, hh, dy, DUMMY + W * H, (240.5, 202.5)), 'pass-Y0', probe)
            ok = ok and run(*variant(ty + hh * tw, tc, tw, hh, dy, DUMMY + W * H, (38.0, 202.5, float(opts.get('ovl', '1')))), 'pass-Y1', probe)
            ok = ok and run(*variant(tc, tc, tw, th // 2, DUMMY, duv), 'pass-C', probe)
            print('  three-pass total %.1f ms (incl. python)' % ((time.perf_counter() - t0) * 1000))
            if not ok:
                break
        elif opts.get('nv12', '0') == '1':
            # pass 1: luma (chroma sink), pass 2: chroma plane as a w x h/2 NV16 texture (luma sink)
            t0 = time.perf_counter()
            okA = run(*variant(ty, tc, tw, th, dy, DUMMY + W * H), 'pass-Y', probe)
            okB = run(*variant(tc, tc, tw, th // 2, DUMMY, duv), 'pass-C', probe)
            print('  two-pass total %.1f ms (incl. python)' % ((time.perf_counter() - t0) * 1000))
            if not (okA and okB):
                break
        else:
            run(ch0, ch1, 'replay', probe)
    for yy in (10, 100, 300, 470):
        px = probe[1] + yy * W + 100
        print('  Y(100,%d) =' % yy, probe[0].m[px:px + 4].hex(),
              ' C =', probe[0].m[probe[1] + W * H + (yy // 2) * W + 100:probe[1] + W * H + (yy // 2) * W + 104].hex())
elif test == 'thumb':
    # CPU-only downscale of a decoder bank (NV12) to an NV16 thumbnail: no GEVG involved
    y0 = int(opts.get('y', '0xb1000000'), 0)
    c0 = int(opts.get('c', hex(y0 + 3840 * 2160)), 0)
    sw, sh, st = int(opts.get('tw', '3840')), int(opts.get('th', '2160')), int(opts.get('step', '8'))
    ow, oh = sw // st, sh // st
    wy, wc = Win(y0, sw * sh), Win(c0, sw * sh // 2)
    Y, C = bytearray(), bytearray()
    for r in range(oh):
        o = wy.off + r * st * sw
        Y += bytes(wy.m[o:o + sw])[::st]
        oc = wc.off + ((r * st) // 2) * sw
        row = bytes(wc.m[oc:oc + sw])
        for u, v in zip(row[0::2 * st], row[1::2 * st]):
            C += bytes((u, v))
    open(opts.get('out', '/tmp/thumb.bin'), 'wb').write(bytes(Y + C))
    print('thumb %dx%d' % (ow, oh), len(Y), len(C))
elif test == 'rgba':
    # 32bpp texture (stock GUI format 0x100) -> 32bpp target (fmt 0), to pack 4 Y or 2 CbCr per texel.
    # mode=exact: 720x480 pattern 1:1 into PRIV (RGBA 720x480 fits PRIV..LISTS), byte compare.
    # mode=speed: decoder bank Y as RGBA 960x1080 -> 180x202 (like one luma band, 4x fewer pixels);
    #             ctl=1 adds the A8 3840x1080 -> 720x202 control (same texel bytes, 8bpp).
    tfmt = int(opts.get('fmt', '0x1b0100'), 0)
    mode = opts.get('mode', 'exact')
    pr = PRIV - ARENA
    if mode == 'exact':
        to = TEX - ARENA
        pat = bytearray(((x * 7 + (x >> 2) * 3 + y * 13) & 255) for y in range(H) for x in range(W * 4))
        if 'abyte' in opts:
            ab = int(opts['abyte'])
            pat[ab::4] = b'\xff' * (W * H)
        pat = bytes(pat)
        arena.m[to:to + W * H * 4] = pat
        arena.m[pr:pr + W * H * 4] = bytes([int(opts.get('bg', '0x56'), 0)]) * (W * H * 4)
        run(path_rect(0, 0, W, H), draw_tex(PRIV, int(opts.get('dfmt', '0'), 0), TEX, W, H, tfmt, tex_matrix(0, 0, W, H), tflags=tflags),
            'rgba-exact', (arena, pr, W * H * 4))
        out = bytes(arena.m[pr:pr + W * H * 4])
        open('/tmp/rgba_out.bin', 'wb').write(out)
        open('/tmp/rgba_pat.bin', 'wb').write(pat)
        rows = [pat[r * W * 4:(r + 1) * W * 4] for r in range(H)]
        flip = b''.join(rows[::-1])
        rev = bytearray(len(pat))
        for k in range(4):
            rev[k::4] = pat[3 - k::4]
        ok_px = sum(1 for i in range(0, len(out), 4) if out[i:i + 4] == rev[i:i + 4])
        print('  byte-reversed exact pixels: %d of %d' % (ok_px, W * H))
        for name, ref in (('same', pat), ('flipped', flip), ('reversed', bytes(rev))):
            bad = [0, 0, 0, 0]
            mx = [0, 0, 0, 0]
            for i in range(0, len(out), 4 * 7):
                for ch in range(4):
                    d = abs(out[i + ch] - ref[i + ch])
                    if d:
                        bad[ch] += 1
                        mx[ch] = max(mx[ch], d)
            print('  vs %s: bad per channel %s max %s (of %d sampled)' % (name, bad, mx, len(out) // 28))
        print('  out[0:16] =', out[:16].hex(), ' pat[0:16] =', pat[:16].hex())
        r = 240
        print('  out row240[0:16] =', out[r * W * 4:r * W * 4 + 16].hex())
        print('  pat row240[0:16] =', pat[r * W * 4:r * W * 4 + 16].hex(), ' row239 =', pat[(H - 1 - r) * W * 4:(H - 1 - r) * W * 4 + 16].hex())
    else:
        y = int(opts.get('y', '0xb1000000'), 0)
        for k in range(int(opts.get('n', '3'))):
            run(path_rect(0, 0, 180, 202), draw_tex(PRIV, 0, y, 960, 1080, tfmt, tex_matrix(0, 0, 180, 202)),
                'rgba-960x1080->180x202', None)
            if opts.get('ctl', '0') == '1':
                run(path_rect(0, 0, 720, 202), draw_tex(PRIV, 0, y, 3840, 1080, 0x001b0018, tex_matrix(0, 0, 720, 202)),
                    'a8-3840x1080->720x202', None)
elif test == 'peek':
    a, n = int(opts['addr'], 0), int(opts.get('n', '1'), 0)
    win = Win(a & ~0xfff, (a & 0xfff) + n * 4)
    for k in range(n):
        print('%08x=%08x' % (a + k * 4, win.rd((a & 0xfff) + k * 4)))
elif test == 'poke':
    a, v = int(opts['addr'], 0), int(opts['val'], 0)
    win = Win(a & ~0xfff, (a & 0xfff) + 4)
    win.wr(a & 0xfff, v)
    print('%08x<=%08x now %08x' % (a, v, win.rd(a & 0xfff)))
elif test == 'dump':
    a, n = int(opts['addr'], 0), int(opts['len'], 0)
    win = Win(a, n)
    open(opts.get('out', '/tmp/dump.bin'), 'wb').write(bytes(win.m[win.off:win.off + n]))
    print('dumped', n)
else:
    sys.exit('unknown test ' + test)

