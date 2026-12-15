"""Correlate per-MB hardware error (crop vs ffmpeg) with CAVLC syntax features.
usage: python -I corr.py stream.264 picture crop.bin x0 y0 w h"""
import importlib.util
import subprocess
import sys

spec = importlib.util.spec_from_file_location('cavlc', __file__.replace('corr.py', 'cavlc.py'))
cv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cv)

src, pic = sys.argv[1], int(sys.argv[2])
crop = open(sys.argv[3], 'rb').read()
x0, y0, w, h = map(int, sys.argv[4:8])
W = 3840
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=eq(n\\,{pic})', '-fps_mode', 'passthrough',
                      '-frames:v', '1', '-pix_fmt', 'nv12', '-f', 'rawvideo', '-'], capture_output=True).stdout
sps, pps, nal = cv.load(src)[pic]
pr = cv.Parser(sps, pps)
pr.parse_slice(nal)


def flat(m):
    if isinstance(m, tuple):
        return [m]
    out = []
    for x in m:
        out += flat(x)
    return out


rows = []
for my in range(h // 16):
    for mx in range(w // 16):
        ax, ay = x0 // 16 + mx, y0 // 16 + my
        mb = pr.mbs[ay * pr.W + ax]
        rd = [sum(abs(crop[(my * 16 + yy) * w + mx * 16 + k] - raw[(y0 + my * 16 + yy) * W + x0 + mx * 16 + k])
                  for k in range(16)) for yy in range(16)]
        d = sum(rd) / 256
        mv = flat(mb.get('mvd', []))
        maxmvd = max([max(abs(a), abs(b)) for a, b in mv], default=0)
        rows.append((d, ax, ay, mb['type'], mb.get('cbp', 0), mb.get('max_level', 0), mb.get('max_prefix', 0),
                     maxmvd, ''.join('x' if v > 16 else '.' for v in rd)))
coded_inter = [r for r in rows if r[3].startswith('P') and r[4]]
print('inter MBs with residual in crop:', len(coded_inter))
for r in sorted(coded_inter, key=lambda r: -r[0]):
    print('%6.1f (%d,%d) %-9s cbp=%2d lvl=%3d pfx=%2d mvd=%3d %s' % r)
print('--- other bad (d>2)')
for r in sorted(rows, key=lambda r: -r[0]):
    if r[0] > 2 and not (r[3].startswith('P') and r[4]):
        print('%6.1f (%d,%d) %-9s cbp=%2d lvl=%3d pfx=%2d mvd=%3d %s' % r)
