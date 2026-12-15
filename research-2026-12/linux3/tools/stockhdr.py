"""Rewrite an x264 CAVLC Annex-B stream (1 ref, P only, POC type 2) to the stock Z50 layout:
stock SPS/PPS (POC type 0, Default matrices in the SPS, pic_init_qp 25) and slice headers with
pic_order_cnt_lsb = 2*n and slice_qp_delta re-based. Slice data bits are copied unchanged.
usage: python -I stockhdr.py in.264 stock_head.264 out.264
"""
import sys


def nals(b):
    i, out = 0, []
    starts = []
    while True:
        j = b.find(b'\x00\x00\x01', i)
        if j < 0:
            break
        starts.append(j + 3)
        i = j + 3
    for k, s in enumerate(starts):
        e = starts[k + 1] - 3 if k + 1 < len(starts) else len(b)
        while e > s and b[e - 1] == 0:  # zero_byte of the next 4-byte start code / trailing zeros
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


def escape(p):
    o, z = bytearray(), 0
    for x in p:
        if z >= 2 and x <= 3:
            o.append(3)
            z = 0
        o.append(x)
        z = z + 1 if x == 0 else 0
    return bytes(o)


class R:
    def __init__(self, d):
        self.d, self.p = d, 0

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


class W:
    def __init__(self):
        self.bits = []

    def u(self, n, v):
        self.bits += [(v >> (n - 1 - i)) & 1 for i in range(n)]

    def ue(self, v):
        v += 1
        n = v.bit_length()
        self.u(n - 1, 0)
        self.u(n, v)

    def se(self, v):
        self.ue(2 * v - 1 if v > 0 else -2 * v)


def lastone(d):
    for i in range(len(d) * 8 - 1, -1, -1):
        if d[i >> 3] >> (7 - (i & 7)) & 1:
            return i
    raise ValueError('no stop bit')


def main():
    src, head, dst = sys.argv[1:4]
    stock = nals(open(head, 'rb').read())
    sps = next(n for n in stock if n[0] & 0x1f == 7)
    pps = next(n for n in stock if n[0] & 0x1f == 8)
    POC_BITS, STOCK_QP = 5, 26 - 1  # stock: log2_max_pic_order_cnt_lsb_minus4 = 1, pic_init_qp_minus26 = -1
    x_qp = None
    out, pic = bytearray(), -1
    for n in nals(open(src, 'rb').read()):
        t = n[0] & 0x1f
        if t == 8:
            r = R(unescape(n[1:]))
            r.ue(); r.ue(); r.u(1); r.u(1); r.ue(); r.ue(); r.ue(); r.u(1); r.u(2)
            x_qp = 26 + r.se()
        if t in (7, 8):
            n = sps if t == 7 else pps
        elif t in (1, 5):
            d = unescape(n[1:])
            r, w = R(d), W()
            first = r.ue(); w.ue(first)
            st = r.ue(); w.ue(st)
            w.ue(r.ue())                      # pps id
            fn = r.u(4); w.u(4, fn)
            if t == 5:
                w.ue(r.ue())                  # idr_pic_id
                pic = 0 if first == 0 else pic
            elif first == 0:
                pic += 1
            w.u(POC_BITS, (2 * pic) % (1 << POC_BITS))
            if st % 5 == 0:                   # P
                ov = r.u(1); w.u(1, ov)
                if ov:
                    w.ue(r.ue())
                w.u(1, r.u(1))                # ref_pic_list_modification_flag_l0 (must be 0)
            if n[0] & 0x60:
                if t == 5:
                    w.u(1, r.u(1)); w.u(1, r.u(1))
                else:
                    a = r.u(1); w.u(1, a)
                    if a:
                        raise SystemExit('adaptive ref pic marking not handled')
            w.se(r.se() + x_qp - STOCK_QP)    # slice_qp_delta re-based to the stock PPS
            dis = r.ue(); w.ue(dis)
            if dis != 1:
                w.se(r.se()); w.se(r.se())
            stop = lastone(d)
            for i in range(r.p, stop):
                w.bits.append(d[i >> 3] >> (7 - (i & 7)) & 1)
            w.bits.append(1)
            while len(w.bits) % 8:
                w.bits.append(0)
            body = bytes(int(''.join(map(str, w.bits[i:i + 8])), 2) for i in range(0, len(w.bits), 8))
            n = n[:1] + escape(body)
        elif t == 6:
            continue                          # drop x264 SEI
        out += b'\x00\x00\x00\x01' + n
    open(dst, 'wb').write(out)
    print('pictures', pic + 1, 'x264 pic_init_qp', x_qp, 'bytes', len(out))


main()
