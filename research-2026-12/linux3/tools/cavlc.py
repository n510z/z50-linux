"""Minimal H.264 CAVLC slice parser (High profile, 4:2:0, frame only, 1 slice/picture, no B, no weighted
prediction, num_ref_idx_l0 = 1) for x264 test streams. Records per-MB syntax for analysis.
usage: python -I cavlc.py stream.264 picture [mbx,mby ...]   (picture = decode index, 0-based)
"""
import sys

# ---------------------------------------------------------------- VLC tables (ffmpeg h264_cavlc.c layout)
CT_LEN = [
    [1, 0, 0, 0, 6, 2, 0, 0, 8, 6, 3, 0, 9, 8, 7, 5, 10, 9, 8, 6, 11, 10, 9, 7, 13, 11, 10, 8, 13, 13, 11, 9,
     13, 13, 13, 10, 14, 14, 13, 11, 14, 14, 14, 13, 15, 15, 14, 14, 15, 15, 15, 14, 16, 15, 15, 15,
     16, 16, 16, 15, 16, 16, 16, 16, 16, 16, 16, 16],
    [2, 0, 0, 0, 6, 2, 0, 0, 6, 5, 3, 0, 7, 6, 6, 4, 8, 6, 6, 4, 8, 7, 7, 5, 9, 8, 8, 6, 11, 9, 9, 6,
     11, 11, 11, 7, 12, 11, 11, 9, 12, 12, 12, 11, 12, 12, 12, 11, 13, 13, 13, 12, 13, 13, 13, 13,
     13, 14, 13, 13, 14, 14, 14, 13, 14, 14, 14, 14],
    [4, 0, 0, 0, 6, 4, 0, 0, 6, 5, 4, 0, 6, 5, 5, 4, 7, 5, 5, 4, 7, 5, 5, 4, 7, 6, 6, 4, 7, 6, 6, 4,
     8, 7, 7, 5, 8, 8, 7, 6, 9, 8, 8, 7, 9, 9, 8, 8, 9, 9, 9, 8, 10, 9, 9, 9, 10, 10, 10, 10,
     10, 10, 10, 10, 10, 10, 10, 10],
]
CT_BITS = [
    [1, 0, 0, 0, 5, 1, 0, 0, 7, 4, 1, 0, 7, 6, 5, 3, 7, 6, 5, 3, 7, 6, 5, 4, 15, 6, 5, 4, 11, 14, 5, 4,
     8, 10, 13, 4, 15, 14, 9, 4, 11, 10, 13, 12, 15, 14, 9, 12, 11, 10, 13, 8, 15, 1, 9, 12,
     11, 14, 13, 8, 7, 10, 9, 12, 4, 6, 5, 8],
    [3, 0, 0, 0, 11, 2, 0, 0, 7, 7, 3, 0, 7, 10, 9, 5, 7, 6, 5, 4, 4, 6, 5, 6, 7, 6, 5, 8, 15, 6, 5, 4,
     11, 14, 13, 4, 15, 10, 9, 4, 11, 14, 13, 12, 8, 10, 9, 8, 15, 14, 13, 12, 11, 10, 9, 12,
     7, 11, 6, 8, 9, 8, 10, 1, 7, 6, 5, 4],
    [15, 0, 0, 0, 15, 14, 0, 0, 11, 15, 13, 0, 8, 12, 14, 12, 15, 10, 11, 11, 11, 8, 9, 10, 9, 14, 13, 9,
     8, 10, 9, 8, 15, 14, 13, 13, 11, 14, 10, 12, 15, 10, 13, 12, 11, 14, 9, 12, 8, 10, 13, 8,
     13, 7, 9, 12, 9, 12, 11, 10, 5, 8, 7, 6, 1, 4, 3, 2],
]
CDC_LEN = [2, 0, 0, 0, 6, 1, 0, 0, 6, 6, 3, 0, 6, 7, 7, 6, 6, 8, 8, 7]
CDC_BITS = [1, 0, 0, 0, 7, 1, 0, 0, 4, 6, 1, 0, 3, 3, 2, 5, 2, 3, 2, 0]
TZ_LEN = [
    [1, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 9], [3, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 6, 6, 6, 6],
    [4, 3, 3, 3, 4, 4, 3, 3, 4, 5, 5, 6, 5, 6], [5, 3, 4, 4, 3, 3, 3, 4, 3, 4, 5, 5, 5],
    [4, 4, 4, 3, 3, 3, 3, 3, 4, 5, 4, 5], [6, 5, 3, 3, 3, 3, 3, 3, 4, 3, 6], [6, 5, 3, 3, 3, 2, 3, 4, 3, 6],
    [6, 4, 5, 3, 2, 2, 3, 3, 6], [6, 6, 4, 2, 2, 3, 2, 5], [5, 5, 3, 2, 2, 2, 4], [4, 4, 3, 3, 1, 3],
    [4, 4, 2, 1, 3], [3, 3, 1, 2], [2, 2, 1], [1, 1]]
TZ_BITS = [
    [1, 3, 2, 3, 2, 3, 2, 3, 2, 3, 2, 3, 2, 3, 2, 1], [7, 6, 5, 4, 3, 5, 4, 3, 2, 3, 2, 3, 2, 1, 0],
    [5, 7, 6, 5, 4, 3, 4, 3, 2, 3, 2, 1, 1, 0], [3, 7, 5, 4, 6, 5, 4, 3, 3, 2, 2, 1, 0],
    [5, 4, 3, 7, 6, 5, 4, 3, 2, 1, 1, 0], [1, 1, 7, 6, 5, 4, 3, 2, 1, 1, 0], [1, 1, 5, 4, 3, 3, 2, 1, 1, 0],
    [1, 1, 1, 3, 3, 2, 2, 1, 0], [1, 0, 1, 3, 2, 1, 1, 1], [1, 0, 1, 3, 2, 1, 1], [0, 1, 1, 2, 1, 3],
    [0, 1, 1, 1, 1], [0, 1, 1, 1], [0, 1, 1], [0, 1]]
CTZ_LEN = [[1, 2, 3, 3], [1, 2, 2], [1, 1]]
CTZ_BITS = [[1, 1, 1, 0], [1, 1, 0], [1, 0]]
RB_LEN = [[1, 1], [1, 2, 2], [2, 2, 2, 2], [2, 2, 2, 3, 3], [2, 2, 3, 3, 3, 3], [2, 3, 3, 3, 3, 3, 3],
          [3, 3, 3, 3, 3, 3, 3, 4, 5, 6, 7, 8, 9, 10, 11]]
RB_BITS = [[1, 0], [1, 1, 0], [3, 2, 1, 0], [3, 2, 1, 1, 0], [3, 2, 3, 2, 1, 0], [3, 0, 1, 3, 2, 5, 4],
           [7, 6, 5, 4, 3, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1]]
INTRA_CBP = [47, 31, 15, 0, 23, 27, 29, 30, 7, 11, 13, 14, 39, 43, 45, 46, 16, 3, 5, 10, 12, 19, 21, 26, 28, 35, 37,
             42, 44, 1, 2, 4, 8, 17, 18, 20, 24, 6, 9, 22, 25, 32, 33, 34, 36, 40, 38, 41]
INTER_CBP = [0, 16, 1, 2, 4, 8, 32, 3, 5, 10, 12, 15, 47, 7, 11, 13, 14, 6, 9, 31, 35, 37, 42, 44, 33, 34, 36, 40,
             39, 43, 45, 46, 17, 18, 20, 24, 19, 21, 26, 28, 23, 27, 29, 30, 22, 25, 38, 41]


def mkvlc(lens, bits, keyf):
    d = {}
    for i, (l, b) in enumerate(zip(lens, bits)):
        if l:
            k = (l, b)
            assert k not in d, ('dup', k)
            d[k] = keyf(i)
    return d


def kraft(d):
    return sum(2.0 ** -l for (l, _) in d)


CT = [mkvlc(CT_LEN[t], CT_BITS[t], lambda i: (i % 4, i // 4)) for t in range(3)]  # (trailing_ones, total)
CT_CDC = mkvlc(CDC_LEN, CDC_BITS, lambda i: (i % 4, i // 4))
TZ = [mkvlc(TZ_LEN[i], TZ_BITS[i], lambda z: z) for i in range(15)]
CTZ = [mkvlc(CTZ_LEN[i], CTZ_BITS[i], lambda z: z) for i in range(3)]
RB = [mkvlc(RB_LEN[i], RB_BITS[i], lambda z: z) for i in range(7)]
assert sorted(INTRA_CBP) == list(range(48)) and sorted(INTER_CBP) == list(range(48))


def selftest():
    for name, d in [('ct0', CT[0]), ('ct1', CT[1]), ('ct2', CT[2]), ('cdc', CT_CDC)] + \
            [('tz%d' % (i + 1), t) for i, t in enumerate(TZ)] + [('ctz%d' % (i + 1), t) for i, t in enumerate(CTZ)] + \
            [('rb%d' % (i + 1), t) for i, t in enumerate(RB)]:
        k = kraft(d)
        # complete codes have Kraft sum 1; ct0/cdc/rb7 have unused codewords (forbidden), allow <= 1
        assert k <= 1.0 + 1e-12, (name, k)
        # prefix-free check
        codes = [format(b, '0%db' % l) for (l, b) in d]
        for a in codes:
            for c in codes:
                assert a == c or not c.startswith(a), (name, a, c)
        print(name, 'kraft %.6f' % k)


# ---------------------------------------------------------------- bit reader
class Bits:
    def __init__(self, d, stop):
        self.d, self.p, self.stop = d, 0, stop

    def u(self, n):
        v = 0
        for _ in range(n):
            v = v << 1 | (self.d[self.p >> 3] >> (7 - (self.p & 7))) & 1
            self.p += 1
        return v

    def ue(self):
        z = 0
        while self.u(1) == 0:
            z += 1
        return (1 << z) - 1 + self.u(z)

    def se(self):
        k = self.ue()
        return (k + 1) // 2 if k & 1 else -(k // 2)

    def vlc(self, table, maxlen=16):
        v = 0
        for l in range(1, maxlen + 1):
            v = v << 1 | self.u(1)
            if (l, v) in table:
                return table[(l, v)]
        raise ValueError('bad vlc at bit %d' % self.p)

    def more(self):
        return self.p < self.stop


def nals(b):
    starts, i = [], 0
    while True:
        j = b.find(b'\x00\x00\x01', i)
        if j < 0:
            break
        starts.append(j + 3)
        i = j + 3
    out = []
    for k, s in enumerate(starts):
        e = starts[k + 1] - 3 if k + 1 < len(starts) else len(b)
        while e > s and b[e - 1] == 0:
            e -= 1
        out.append(b[s:e])
    return out


def unescape(p):
    o, z = bytearray(), 0
    for x in p:
        if z >= 2 and x == 3:
            z = 0
            continue
        o.append(x)
        z = z + 1 if x == 0 else 0
    return bytes(o)


def lastone(d):
    for i in range(len(d) * 8 - 1, -1, -1):
        if d[i >> 3] >> (7 - (i & 7)) & 1:
            return i


# ---------------------------------------------------------------- parameter sets
def parse_sps(d):
    r = Bits(d, len(d) * 8)
    s = {'profile': r.u(8)}
    r.u(8)
    s['level'] = r.u(8)
    r.ue()
    if s['profile'] in (100, 110, 122, 244, 44, 83, 86, 118, 128):
        s['chroma'] = r.ue()
        assert s['chroma'] == 1
        r.ue(); r.ue(); r.u(1)
        if r.u(1):
            for i in range(8):
                assert r.u(1) == 0, 'explicit scaling lists not handled'
    s['log2_fn'] = r.ue() + 4
    s['poc_type'] = r.ue()
    if s['poc_type'] == 0:
        s['log2_poc'] = r.ue() + 4
    elif s['poc_type'] == 1:
        raise SystemExit('poc type 1')
    r.ue(); r.u(1)
    s['w'] = r.ue() + 1
    s['h'] = r.ue() + 1
    assert r.u(1) == 1  # frame_mbs_only
    return s


def parse_pps(d):
    r = Bits(d, len(d) * 8)
    p = {}
    r.ue(); r.ue()
    p['cabac'] = r.u(1)
    assert p['cabac'] == 0
    r.u(1)
    assert r.ue() == 0
    p['nref'] = r.ue() + 1
    r.ue()
    r.u(1); r.u(2)
    p['qp'] = 26 + r.se()
    r.se()
    p['cqp'] = r.se()
    p['dbf'] = r.u(1)
    p['cip'] = r.u(1)
    p['rpc'] = r.u(1)
    p['t8x8'] = 0
    if r.p < lastone(d):
        p['t8x8'] = r.u(1)
    return p


# ---------------------------------------------------------------- residual
def residual_block(r, nc, maxc, info):
    if nc == -1:
        t1, tc = r.vlc(CT_CDC, 8)
    elif nc >= 8:
        v = r.u(6)
        if v == 3:
            t1, tc = 0, 0
        else:
            t1, tc = v & 3, (v >> 2) + 1
            assert t1 <= tc
    else:
        t1, tc = r.vlc(CT[0 if nc < 2 else 1 if nc < 4 else 2])
    coef = [0] * maxc
    if tc == 0:
        return 0, coef
    assert tc <= maxc, (tc, maxc)
    levels = []
    sl = 1 if tc > 10 and t1 < 3 else 0
    for i in range(tc):
        if i < t1:
            levels.append(-1 if r.u(1) else 1)
            continue
        lp = 0
        while r.u(1) == 0:
            lp += 1
        info['max_prefix'] = max(info.get('max_prefix', 0), lp)
        lc = min(15, lp) << sl
        if sl > 0 or lp >= 14:
            size = 4 if (lp == 14 and sl == 0) else (lp - 3 if lp >= 15 else sl)
            if size:
                lc += r.u(size)
        if lp >= 15 and sl == 0:
            lc += 15
        if lp >= 16:
            lc += (1 << (lp - 3)) - 4096
        if i == t1 and t1 < 3:
            lc += 2
        lv = (lc + 2) >> 1 if lc % 2 == 0 else (-lc - 1) >> 1
        levels.append(lv)
        if sl == 0:
            sl = 1
        if abs(lv) > (3 << (sl - 1)) and sl < 6:
            sl += 1
        info['max_level'] = max(info.get('max_level', 0), abs(lv))
        if lp >= 14:
            info['escapes'] = info.get('escapes', 0) + 1
    tz = 0
    if tc < maxc:
        tz = r.vlc(CTZ[tc - 1], 3) if maxc == 4 else r.vlc(TZ[tc - 1], 9)
    runs = []
    zl = tz
    for i in range(tc - 1):
        if zl > 0:
            rb = r.vlc(RB[min(zl, 7) - 1], 11)
        else:
            rb = 0
        runs.append(rb)
        zl -= rb
    runs.append(zl)
    k = -1
    for i in range(tc - 1, -1, -1):
        k += runs[i] + 1
        coef[k] = levels[i]
    return tc, coef


# block geometry
def blk_xy(b):  # luma4x4BlkIdx -> (x4, y4) in 4x4 units within MB
    i8, i4 = b // 4, b % 4
    return (i8 % 2) * 2 + i4 % 2, (i8 // 2) * 2 + i4 // 2


XY2BLK = {blk_xy(b): b for b in range(16)}


class Parser:
    def __init__(self, sps, pps):
        self.s, self.p = sps, pps
        self.W, self.H = sps['w'], sps['h']

    def parse_slice(self, nal, want=()):
        t = nal[0] & 0x1f
        d = unescape(nal[1:])
        r = Bits(d, lastone(d))
        s, p = self.s, self.p
        first = r.ue()
        st = r.ue() % 5
        r.ue()
        r.u(s['log2_fn'])
        if t == 5:
            r.ue()
        if s['poc_type'] == 0:
            r.u(s['log2_poc'])
        nref = p['nref']
        if st == 0:
            if r.u(1):
                nref = r.ue() + 1
            assert r.u(1) == 0  # no reordering
        if nal[0] & 0x60:
            if t == 5:
                r.u(1); r.u(1)
            else:
                assert r.u(1) == 0
        qp = p['qp'] + r.se()
        if p['dbf']:
            if r.ue() != 1:
                r.se(); r.se()
        assert nref == 1
        W, H = self.W, self.H
        n = W * H
        self.nnz = [[None] * 16 for _ in range(n)]   # luma total_coeff per 4x4, None = MB not decoded yet
        self.cnnz = [[[0] * 4, [0] * 4] for _ in range(n)]
        self.mbs = [None] * n
        addr = first
        more = True
        while more:
            if st == 0:
                run = r.ue()
                for _ in range(run):
                    self.nnz[addr] = [0] * 16
                    self.mbs[addr] = {'type': 'SKIP', 'qp': qp}
                    addr += 1
                if run > 0:
                    more = r.more()
            if more:
                mb_start = r.p
                mb, qp = self.macroblock(r, addr, st, qp)
                mb['bits'] = (mb_start, r.p)
                self.mbs[addr] = mb
                addr += 1
            more = r.more()
        return {'type': 'P' if st == 0 else 'I', 'mbs_done': addr, 'end_bit': r.p, 'stop_bit': r.stop,
                'n': n}

    def nN(self, addr, x4, y4):
        """total_coeff of the luma 4x4 at (x4,y4) relative to MB addr (may be -1 = neighbour MB)."""
        W = self.W
        mx, my = addr % W, addr // W
        if x4 < 0:
            mx -= 1
            x4 += 4
        if y4 < 0:
            my -= 1
            y4 += 4
        if mx < 0 or my < 0:
            return None
        a = my * W + mx
        if self.nnz[a] is None or self.nnz[a][XY2BLK[(x4, y4)]] is None:
            return None
        return self.nnz[a][XY2BLK[(x4, y4)]]

    def nc_luma(self, addr, b, cur):
        x4, y4 = blk_xy(b)
        def get(x, y):
            if x >= 0 and y >= 0:
                return cur[XY2BLK[(x, y)]]
            return self.nN(addr, x, y)
        a, bb = get(x4 - 1, y4), get(x4, y4 - 1)
        if a is not None and bb is not None:
            return (a + bb + 1) >> 1
        if a is not None:
            return a
        if bb is not None:
            return bb
        return 0

    def nc_chroma(self, addr, c, b, cur):
        W = self.W
        x, y = b % 2, b // 2
        def get(xx, yy):
            mx, my = addr % W, addr // W
            if xx >= 0 and yy >= 0:
                return cur[yy * 2 + xx]
            if xx < 0:
                mx -= 1; xx += 2
            if yy < 0:
                my -= 1; yy += 2
            if mx < 0 or my < 0:
                return None
            a = my * W + mx
            if self.mbs[a] is None:
                return None
            return self.cnnz[a][c][yy * 2 + xx]
        a, bb = get(x - 1, y), get(x, y - 1)
        if a is not None and bb is not None:
            return (a + bb + 1) >> 1
        if a is not None:
            return a
        if bb is not None:
            return bb
        return 0

    def macroblock(self, r, addr, st, qp):
        p = self.p
        mt = r.ue()
        mb = {'addr': addr, 'mbx': addr % self.W, 'mby': addr // self.W, 'raw_type': mt}
        intra = True
        if st == 0:
            if mt < 5:
                intra = False
            else:
                mt -= 5
        t8 = 0
        cur = [None] * 16
        if not intra:
            mb['type'] = ['P16x16', 'P16x8', 'P8x16', 'P8x8', 'P8x8ref0'][mt]
            if mt < 3:
                mb['mvd'] = [(r.se(), r.se()) for _ in range(1 if mt == 0 else 2)]
                small = False
            else:
                subs = [r.ue() for _ in range(4)]
                mb['sub'] = subs
                mb['mvd'] = [[(r.se(), r.se()) for _ in range([1, 2, 2, 4][sb])] for sb in subs]
                small = any(sb != 0 for sb in subs)
            cbp = INTER_CBP[r.ue()]
            if cbp & 15 and p['t8x8'] and not small:
                t8 = r.u(1)
            i16 = False
        elif mt == 25:
            raise SystemExit('I_PCM at %d' % addr)
        elif mt == 0:
            if p['t8x8']:
                t8 = r.u(1)
            mb['type'] = 'I8x8' if t8 else 'I4x4'
            modes = []
            for _ in range(4 if t8 else 16):
                modes.append('p' if r.u(1) else r.u(3))
            mb['ipred'] = modes
            mb['cpred'] = r.ue()
            cbp = INTRA_CBP[r.ue()]
            i16 = False
        else:
            i16 = True
            mb['type'] = 'I16'
            mb['i16pred'] = ['V', 'H', 'DC', 'Plane'][(mt - 1) % 4]
            cbp = (15 if mt >= 13 else 0) | (((mt - 1) // 4) % 3) << 4
            mb['cpred'] = r.ue()
        mb['cbp'] = cbp
        mb['t8x8'] = t8
        info = {}
        if (cbp & 15) or (cbp >> 4) or i16:
            dq = r.se()
            mb['dqp'] = dq
            qp = (qp + dq + 52) % 52
            if i16:
                tc, c = residual_block(r, self.nc_luma(addr, 0, cur), 16, info)
                mb['dc_tc'] = tc
                mb['dc'] = c
            for i8 in range(4):
                for i4 in range(4):
                    b = i8 * 4 + i4
                    if cbp & (1 << i8):
                        nc = self.nc_luma(addr, b, cur)
                        tc, c = residual_block(r, nc, 15 if i16 else 16, info)
                        cur[b] = tc
                    else:
                        cur[b] = 0
            cc = [[0] * 4, [0] * 4]
            if (cbp >> 4) & 3:
                mb['cdc'] = []
                for ci in range(2):
                    tc, c = residual_block(r, -1, 4, info)
                    mb['cdc'].append(c)
            if (cbp >> 4) & 2:
                for ci in range(2):
                    for b in range(4):
                        nc = self.nc_chroma(addr, ci, b, cc[ci])
                        tc, c = residual_block(r, nc, 15, info)
                        cc[ci][b] = tc
            self.cnnz[addr] = cc
        else:
            cur = [0] * 16
        self.nnz[addr] = cur
        mb['nnz'] = cur
        mb['qp'] = qp
        mb.update(info)
        return mb, qp


def load(path):
    b = open(path, 'rb').read()
    sps = pps = None
    pics = []
    for n in nals(b):
        t = n[0] & 0x1f
        if t == 7:
            sps = parse_sps(unescape(n[1:]))
        elif t == 8:
            pps = parse_pps(unescape(n[1:]))
        elif t in (1, 5):
            pics.append((sps, pps, n))
    return pics


def main():
    if sys.argv[1] == '-selftest':
        selftest()
        return
    pics = load(sys.argv[1])
    k = int(sys.argv[2])
    sps, pps, nal = pics[k]
    pr = Parser(sps, pps)
    res = pr.parse_slice(nal)
    print('picture', k, res)
    for a in sys.argv[3:]:
        x, y = map(int, a.split(','))
        mb = pr.mbs[y * pr.W + x]
        print((x, y), {kk: v for kk, v in mb.items() if kk not in ('dc',)})
    return pr


if __name__ == '__main__':
    main()
