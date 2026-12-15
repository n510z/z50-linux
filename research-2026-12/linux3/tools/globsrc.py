"""Global SSD search (FFT) for the source of a hardware-wrong block, in ffmpeg pictures (all 16 qpel phases).
usage: python -I globsrc.py stream.264 crop.bin x0 y0 w h  mbx,mby,r0,r1,c0,c1  pic [pic...]"""
import importlib.util
import subprocess
import sys

import numpy as np

spec = importlib.util.spec_from_file_location('mvs', __file__.replace('globsrc.py', 'mvsearch_lib.py'))
src = sys.argv[1]
cropb = open(sys.argv[2], 'rb').read()
x0, y0, w, h = map(int, sys.argv[3:7])
mbx, mby, r0, r1, c0, c1 = map(int, sys.argv[7].split(','))
pics = list(map(int, sys.argv[8:]))
W, H = 3840, 2160


def ffpic(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=eq(n\\,{n})', '-fps_mode', 'passthrough',
                          '-frames:v', '1', '-pix_fmt', 'nv12', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw[:W * H], np.uint8).reshape(H, W).astype(np.float64)


hw = np.frombuffer(cropb[:w * h], np.uint8).reshape(h, w).astype(np.float64)
py, px = mby * 16 + r0, mbx * 16 + c0
T = hw[py - y0:py - y0 + r1 - r0 + 1, px - x0:px - x0 + c1 - c0 + 1]
th, tw = T.shape


def clip(a):
    return np.clip(a, 0, 255)


def tap6(a, axis):
    s = lambda k: np.take(a, range(k, a.shape[axis] - 5 + k), axis=axis)
    return s(0) - 5 * s(1) + 20 * s(2) + 20 * s(3) - 5 * s(4) + s(5)


def phases(F):
    F = F.astype(np.int64)
    hh1 = tap6(F, 1)
    Hh = clip((hh1 + 16) >> 5)
    Vh = clip((tap6(F, 0) + 16) >> 5)
    C = clip((tap6(hh1, 0) + 512) >> 10)
    ny, nx = F.shape[0] - 8, F.shape[1] - 8
    G = lambda dy, dx: F[3 + dy:3 + dy + ny, 3 + dx:3 + dx + nx]
    b = lambda dy: Hh[3 + dy:3 + dy + ny, 1:1 + nx]
    hv = lambda dx: Vh[1:1 + ny, 3 + dx:3 + dx + nx]
    j = C[1:1 + ny, 1:1 + nx]
    av = lambda a, b_: (a + b_ + 1) >> 1
    yield (0, 0), G(0, 0)
    yield (1, 0), av(G(0, 0), b(0))
    yield (2, 0), b(0)
    yield (3, 0), av(G(0, 1), b(0))
    yield (0, 1), av(G(0, 0), hv(0))
    yield (0, 2), hv(0)
    yield (0, 3), av(G(1, 0), hv(0))
    yield (2, 2), j
    yield (2, 1), av(b(0), j)
    yield (2, 3), av(j, b(1))
    yield (1, 2), av(hv(0), j)
    yield (3, 2), av(j, hv(1))
    yield (1, 1), av(b(0), hv(0))
    yield (3, 1), av(b(0), hv(1))
    yield (1, 3), av(hv(0), b(1))
    yield (3, 3), av(hv(1), b(1))


def ssd_map(I, T):
    I = I.astype(np.float64)
    sh = (I.shape[0] + th, I.shape[1] + tw)
    fI = np.fft.rfft2(I, sh)
    corr = np.fft.irfft2(fI * np.conj(np.fft.rfft2(T, sh)), sh)[:I.shape[0] - th + 1, :I.shape[1] - tw + 1]
    c = np.cumsum(np.cumsum(np.pad(I * I, ((1, 0), (1, 0))), 0), 1)
    s2 = c[th:, tw:] - c[:-th, tw:] - c[th:, :-tw] + c[:-th, :-tw]
    return s2 - 2 * corr + (T * T).sum()


print('target (%d,%d) rows %d-%d cols %d-%d at pic (%d,%d)' % (mbx, mby, r0, r1, c0, c1, py, px))
print(T.astype(int))
for p in pics:
    F = np.pad(ffpic(p), 8, mode='edge')
    best = []
    for (fx, fy), pl in phases(F):
        m = ssd_map(pl, T)
        idx = np.argsort(m, axis=None)[:3]
        for i in idx:
            yy, xx = divmod(int(i), m.shape[1])
            # plane origin = F[3][3] = picture (-5,-5)
            best.append((round(float(m.flat[i])), yy - 5, xx - 5, fx, fy))
    best.sort()
    print('pic', p, 'best (ssd, y, x, fx, fy):')
    for bb in best[:6]:
        print('    ', bb, ' offset from target: dy=%+d dx=%+d' % (bb[1] - py, bb[2] - px))
