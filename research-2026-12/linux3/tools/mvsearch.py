"""Brute-force the quarter-pel luma MV that reproduces a rectangle of an inter MB, for both the hardware output
(bank crop) and ffmpeg's decode, using H.264 6-tap interpolation of ffmpeg's reference picture.
usage: python -I mvsearch.py stream.264 refpic pic crop.bin x0 y0 w h  mbx,mby,r0,r1,c0,c1 ...   (rect inclusive)"""
import subprocess
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

src, refpic, pic = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cropb = open(sys.argv[4], 'rb').read()
x0, y0, w, h = map(int, sys.argv[5:9])
W, H = 3840, 2160
R = 100  # search range in full pels


def ffpic(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=eq(n\\,{n})', '-fps_mode', 'passthrough',
                          '-frames:v', '1', '-pix_fmt', 'nv12', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw[:W * H], np.uint8).reshape(H, W).astype(np.int32)


ref = np.pad(ffpic(refpic), 160, mode='edge')  # padded: coordinate (y,x) -> (y+160, x+160)
cur = ffpic(pic)
hw = np.frombuffer(cropb[:w * h], np.uint8).reshape(h, w).astype(np.int32)


def clip(a):
    return np.clip(a, 0, 255)


def tap6(a, axis):
    s = lambda k: np.take(a, range(k, a.shape[axis] - 5 + k), axis=axis)
    return s(0) - 5 * s(1) + 20 * s(2) + 20 * s(3) - 5 * s(4) + s(5)


def phases(win):
    """win: full-pel window. Returns dict (fx,fy)->plane aligned so plane[y][x] = sample at win[y+3][x+3]+frac."""
    F = win
    hh1 = tap6(F, 1)                      # [Y, X-5]: half at (x+2.5) of F columns -> index x => between F[x+2],F[x+3]
    Hh = clip((hh1 + 16) >> 5)
    vh1 = tap6(F, 0)
    Vh = clip((vh1 + 16) >> 5)
    C = clip((tap6(hh1, 0) + 512) >> 10)  # [Y-5, X-5]
    ny, nx = F.shape[0] - 8, F.shape[1] - 8
    G = lambda dy, dx: F[3 + dy:3 + dy + ny, 3 + dx:3 + dx + nx]
    b = lambda dy: Hh[3 + dy:3 + dy + ny, 1:1 + nx]     # half between G(x) and G(x+1) at row y+dy
    hv = lambda dx: Vh[1:1 + ny, 3 + dx:3 + dx + nx]    # half between G(y) and G(y+1) at column x+dx
    j = C[1:1 + ny, 1:1 + nx]
    av = lambda a, b_: (a + b_ + 1) >> 1
    P = {}
    P[(0, 0)] = G(0, 0)
    P[(1, 0)] = av(G(0, 0), b(0))
    P[(2, 0)] = b(0)
    P[(3, 0)] = av(G(0, 1), b(0))
    P[(0, 1)] = av(G(0, 0), hv(0))
    P[(0, 2)] = hv(0)
    P[(0, 3)] = av(G(1, 0), hv(0))
    P[(2, 2)] = j
    P[(2, 1)] = av(b(0), j)
    P[(2, 3)] = av(j, b(1))
    P[(1, 2)] = av(hv(0), j)
    P[(3, 2)] = av(j, hv(1))
    P[(1, 1)] = av(b(0), hv(0))
    P[(3, 1)] = av(b(0), hv(1))
    P[(1, 3)] = av(hv(0), b(1))
    P[(3, 3)] = av(hv(1), b(1))
    return P


def search(target, py, px):
    """target block at picture position (py,px); return sorted [(sad, mvx, mvy)] qpel."""
    th, tw = target.shape
    oy, ox = py - R - 3 + 160, px - R - 3 + 160
    win = ref[oy:oy + 2 * R + th + 12, ox:ox + 2 * R + tw + 12]
    P = phases(win)
    res = []
    for (fx, fy), pl in P.items():
        v = swv(pl[:2 * R + th + 1, :2 * R + tw + 1], (th, tw))  # [dy, dx, th, tw], dy=0 <-> -R
        sad = np.abs(v - target).sum(axis=(2, 3))
        idx = np.argsort(sad, axis=None)[:3]
        for i in idx:
            dy, dx = divmod(int(i), sad.shape[1])
            res.append((int(sad.flat[i]), (dx - R) * 4 + fx, (dy - R) * 4 + fy))
    res.sort()
    return res[:4]


for spec in sys.argv[9:]:
    mbx, mby, r0, r1, c0, c1 = map(int, spec.split(','))
    py, px = mby * 16 + r0, mbx * 16 + c0
    t_hw = hw[py - y0:py - y0 + r1 - r0 + 1, px - x0:px - x0 + c1 - c0 + 1]
    t_ff = cur[py:py + r1 - r0 + 1, px:px + c1 - c0 + 1]
    print('MB (%d,%d) rows %d-%d cols %d-%d  hw-ff diff %d' % (mbx, mby, r0, r1, c0, c1, np.abs(t_hw - t_ff).sum()))
    print('   ff best:', search(t_ff, py, px))
    print('   hw best:', search(t_hw, py, px))
