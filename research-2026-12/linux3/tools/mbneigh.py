"""Neighbourhood of bad vs good coded MBs. usage: python -I mbneigh.py stream.264 picture crop.bin x0 y0 w h"""
import re
import subprocess
import sys
from collections import Counter

src, pic = sys.argv[1], int(sys.argv[2])
crop = open(sys.argv[3], 'rb').read()
x0, y0, w, h = map(int, sys.argv[4:8])
W, H = 3840, 2160
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=eq(n\\,{pic})', '-fps_mode', 'passthrough',
                      '-frames:v', '1', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
dbg = subprocess.run(['ffmpeg', '-hide_banner', '-threads', '1', '-debug', 'mb_type', '-i', src, '-frames:v', str(pic + 1),
                      '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
maps, cur = [], None
for line in dbg.splitlines():
    if 'New frame, type:' in line:
        cur = []
        maps.append(cur)
        continue
    m = re.match(r'^\[h264 @ [0-9a-f]+\]\s+\d+\s(.*)$', line)
    if cur is not None and m and len(m.group(1)) >= 3 * 240 - 2:
        cur.append(m.group(1))
mb = maps[pic]


def t(x, y):
    if x < 0 or y < 0 or x >= 240 or y >= 135:
        return '#'
    return mb[y][x * 3:x * 3 + 2]


def bad(mx, my):
    d = 0
    for yy in range(16):
        ry = my * 16 - y0 + yy
        rx = mx * 16 - x0
        d += sum(abs(p - q) for p, q in zip(crop[ry * w + rx: ry * w + rx + 16],
                                            raw[(my * 16 + yy) * W + mx * 16: (my * 16 + yy) * W + mx * 16 + 16]))
    return d / 256 > 2


stats = {True: Counter(), False: Counter()}
for my in range(y0 // 16, (y0 + h) // 16):
    for mx in range(x0 // 16, (x0 + w) // 16):
        c = t(mx, my)
        if c[0] == 'S':
            continue
        b = bad(mx, my)
        key = f'{c[0]} above={t(mx, my - 1)[0]} left={t(mx - 1, my)[0]} aboveright={t(mx + 1, my - 1)[0]}'
        stats[b][key] += 1
        if b:
            print('BAD', (mx, my), 'self', repr(c), 'A', repr(t(mx - 1, my)), 'B', repr(t(mx, my - 1)),
                  'C', repr(t(mx + 1, my - 1)), 'D', repr(t(mx - 1, my - 1)))
for b in (True, False):
    print('BAD' if b else 'GOOD', stats[b].most_common(12))
