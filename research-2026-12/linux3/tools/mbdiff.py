"""Per-MB diff of a bank crop vs ffmpeg decode, with ffmpeg MB types.
usage: python -I mbdiff.py stream.264 picture crop.bin x0 y0 w h"""
import re
import subprocess
import sys

src, pic = sys.argv[1], int(sys.argv[2])
crop = open(sys.argv[3], 'rb').read()
x0, y0, w, h = map(int, sys.argv[4:8])
W, H = 3840, 2160
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=eq(n\\,{pic})', '-fps_mode', 'passthrough',
                      '-frames:v', '1', '-pix_fmt', 'nv12', '-f', 'rawvideo', '-'], capture_output=True).stdout
assert len(raw) == W * H * 3 // 2, len(raw)
dbg = subprocess.run(['ffmpeg', '-hide_banner', '-threads', '1', '-debug', 'mb_type', '-i', src, '-frames:v', str(pic + 1),
                      '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
maps, cur = [], None
for line in dbg.splitlines():
    if 'New frame, type:' in line:
        cur = []
        maps.append(cur)
        continue
    m = re.match(r'^\[h264 @ [0-9a-f]+\]\s+\d+\s(.*)$', line)
    if cur is not None and m and len(m.group(1)) >= 3 * 240 - 2 and not re.match(r'^[\d\s]+$', m.group(1)):
        cur.append(m.group(1))
mbmap = maps[pic]
mbx0, mby0 = x0 // 16, y0 // 16
print('picture', pic, 'map rows', len(mbmap))
bad = {}
tot = {}
lines = []
for my in range(h // 16):
    row = ''
    for mx in range(w // 16):
        d = 0
        for yy in range(16):
            ry = (my * 16 + yy)
            a = crop[ry * w + mx * 16: ry * w + mx * 16 + 16]
            b = raw[(y0 + ry) * W + x0 + mx * 16: (y0 + ry) * W + x0 + mx * 16 + 16]
            d += sum(abs(p - q) for p, q in zip(a, b))
        d /= 256
        t = mbmap[mby0 + my][(mbx0 + mx) * 3] if mby0 + my < len(mbmap) else '?'
        tot[t] = tot.get(t, 0) + 1
        if d > 2:
            bad[t] = bad.get(t, 0) + 1
            full = mbmap[mby0 + my][(mbx0 + mx) * 3:(mbx0 + mx) * 3 + 3]
            rowsd = [sum(abs(crop[(my*16+yy)*w+mx*16+k]-raw[(y0+my*16+yy)*W+x0+mx*16+k]) for k in range(16)) for yy in range(16)]
            colsd = [sum(abs(crop[(my*16+yy)*w+mx*16+k]-raw[(y0+my*16+yy)*W+x0+mx*16+k]) for yy in range(16)) for k in range(16)]
            print(f'MB ({mbx0+mx},{mby0+my}) type {full!r} mean|dY|={d:.1f} rows={rowsd} cols={colsd}')
            if '-dump' in sys.argv:
                for yy in range(16):
                    print('  hw ', ' '.join('%3d' % crop[(my*16+yy)*w+mx*16+k] for k in range(16)), '| ff', ' '.join('%3d' % raw[(y0+my*16+yy)*W+x0+mx*16+k] for k in range(16)))
        row += t if d > 2 else ('.' if t != 'S' else ' ')
    lines.append(row)
print('\n'.join(lines))
print('MB types in crop:', tot)
print('bad (mean |dY| > 2):', bad)
