"""For each inter MB in the crop: derived MVs, and per-4x4 whether MC(ref, mv) reproduces hw / ffmpeg exactly
(checked only on 4x4 blocks with no residual, away from MB/partition edges is NOT required: we report raw diffs).
usage: python -I mvcheck.py stream.264 refpic pic crop.bin x0 y0 w h [mbx,mby ...]"""
import importlib.util
import subprocess
import sys

import numpy as np


def load(name):
    spec = importlib.util.spec_from_file_location(name, __file__.replace('mvcheck.py', name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cv, mvp = load('cavlc'), load('mvpred')
src, refpic, pic = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cropb = open(sys.argv[4], 'rb').read()
x0, y0, w, h = map(int, sys.argv[5:9])
only = [tuple(map(int, a.split(','))) for a in sys.argv[9:]]
W, H = 3840, 2160


def ffpic(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=eq(n\\,{n})', '-fps_mode', 'passthrough',
                          '-frames:v', '1', '-pix_fmt', 'nv12', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw[:W * H], np.uint8).reshape(H, W).astype(np.int64)


refp = np.pad(ffpic(refpic), 200, mode='edge')
cur = ffpic(pic)
hw = np.frombuffer(cropb[:w * h], np.uint8).reshape(h, w).astype(np.int64)
sps, pps, nal = cv.load(src)[pic]
pr = cv.Parser(sps, pps)
pr.parse_slice(nal)
parts = mvp.compute(pr)


def tap6(a, axis):
    s = lambda k: np.take(a, range(k, a.shape[axis] - 5 + k), axis=axis)
    return s(0) - 5 * s(1) + 20 * s(2) + 20 * s(3) - 5 * s(4) + s(5)


def mc(py, px, bh, bw, mv):
    """H.264 luma prediction block at picture (py,px) size bh x bw with qpel mv."""
    ix, iy, fx, fy = px + (mv[0] >> 2), py + (mv[1] >> 2), mv[0] & 3, mv[1] & 3
    F = refp[iy - 3 + 200:iy + bh + 5 + 200, ix - 3 + 200:ix + bw + 5 + 200]
    clip = lambda a: np.clip(a, 0, 255)
    hh1 = tap6(F, 1)
    Hh = clip((hh1 + 16) >> 5)
    Vh = clip((tap6(F, 0) + 16) >> 5)
    C = clip((tap6(hh1, 0) + 512) >> 10)
    G = lambda dy, dx: F[3 + dy:3 + dy + bh, 3 + dx:3 + dx + bw]
    b = lambda dy: Hh[3 + dy:3 + dy + bh, 1:1 + bw]
    hv = lambda dx: Vh[1:1 + bh, 3 + dx:3 + dx + bw]
    j = C[1:1 + bh, 1:1 + bw]
    av = lambda a, b_: (a + b_ + 1) >> 1
    return {(0, 0): lambda: G(0, 0), (1, 0): lambda: av(G(0, 0), b(0)), (2, 0): lambda: b(0),
            (3, 0): lambda: av(G(0, 1), b(0)), (0, 1): lambda: av(G(0, 0), hv(0)), (0, 2): lambda: hv(0),
            (0, 3): lambda: av(G(1, 0), hv(0)), (2, 2): lambda: j, (2, 1): lambda: av(b(0), j),
            (2, 3): lambda: av(j, b(1)), (1, 2): lambda: av(hv(0), j), (3, 2): lambda: av(j, hv(1)),
            (1, 1): lambda: av(b(0), hv(0)), (3, 1): lambda: av(b(0), hv(1)), (1, 3): lambda: av(hv(0), b(1)),
            (3, 3): lambda: av(hv(1), b(1))}[(fx, fy)]()


tot_ok = tot_n = 0
from collections import defaultdict
stat = defaultdict(lambda: [0, 0, 0, 0])  # (relmin,relmax) -> [parts, hwbad parts, 4x4s, hwbad 4x4s]
for my in range(h // 16):
    for mx in range(w // 16):
        ax, ay = x0 // 16 + mx, y0 // 16 + my
        addr = ay * pr.W + ax
        mb = pr.mbs[addr]
        if not mb['type'].startswith('P') and mb['type'] != 'SKIP':
            continue
        nnz = mb.get('nnz', [0] * 16)
        # per 4x4: residual-free and not on MB edge rows/cols affected by deblock -> compare interior 2x2 of each 4x4
        rep = []
        for (x4, y4, w4, h4, p_, mv) in parts[addr]:
            top = ay * 16 + y4 * 4 + (mv[1] >> 2) - (2 if mv[1] & 3 else 0)
            bot = ay * 16 + y4 * 4 + h4 * 4 - 1 + (mv[1] >> 2) + (3 if mv[1] & 3 else 0)
            key = (top // 16 - ay, bot // 16 - ay)
            n0 = len(rep)
            pred = mc(ay * 16 + y4 * 4, ax * 16 + x4 * 4, h4 * 4, w4 * 4, mv)
            for yy in range(h4):
                for xx in range(w4):
                    if nnz[cv.XY2BLK[(x4 + xx, y4 + yy)]]:
                        continue
                    py, px = ay * 16 + (y4 + yy) * 4, ax * 16 + (x4 + xx) * 4
                    pb = pred[yy * 4 + 1:yy * 4 + 3, xx * 4 + 1:xx * 4 + 3]
                    fb = cur[py + 1:py + 3, px + 1:px + 3]
                    hb = hw[py + 1 - y0:py + 3 - y0, px + 1 - x0:px + 3 - x0]
                    rep.append((int(np.abs(pb - fb).sum()), int(np.abs(pb - hb).sum())))
            sub = rep[n0:]
            s = stat[key]
            s[0] += 1
            s[1] += any(b > 0 for a, b in sub)
            s[2] += len(sub)
            s[3] += sum(1 for a, b in sub if b > 0)
        ffbad = sum(1 for a, b in rep if a > 0)
        hwbad = sum(1 for a, b in rep if b > 0)
        tot_n += len(rep)
        tot_ok += len(rep) - ffbad
        if (ax, ay) in only or (mb['type'] != 'SKIP' and (hwbad or ffbad)) or (mb['type'] == 'SKIP' and ffbad):
            print((ax, ay), mb['type'], 'mvd', mb.get('mvd'), '| ffbad %d hwbad %d of %d' % (ffbad, hwbad, len(rep)))
            for (x4, y4, w4, h4, p_, mv) in parts[addr]:
                print('      part (%d,%d %dx%d) mvp %s mv %s' % (x4, y4, w4, h4, p_, mv))
for k in sorted(stat):
    print('ref MB rows rel %s: parts %d hwbad %d | 4x4 %d hwbad %d' % ((k,) + tuple(stat[k])))
print('MC check vs ffmpeg: %d/%d residual-free 4x4 interiors exact' % (tot_ok, tot_n))
