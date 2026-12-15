"""For each wrong row of the bad MBs, find which ffmpeg picture (0..4) at which vertical offset it matches.
usage: python -I rowsrc.py stream.264 crop.bin x0 y0 w h picture"""
import subprocess
import sys

src = sys.argv[1]
crop = open(sys.argv[2], 'rb').read()
x0, y0, w, h, pic = map(int, sys.argv[3:8])
W, H = 3840, 2160
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-frames:v', '6', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'],
                     capture_output=True).stdout
fs = W * H
pics = [raw[i * fs:(i + 1) * fs] for i in range(len(raw) // fs)]
cur = pics[pic]
for my in range(h // 16):
    for mx in range(w // 16):
        for yy in range(16):
            ry, cx = my * 16 + yy, mx * 16
            a = crop[ry * w + cx: ry * w + cx + 16]
            gy, gx = y0 + ry, x0 + cx
            if sum(abs(p - q) for p, q in zip(a, cur[gy * W + gx: gy * W + gx + 16])) <= 32:
                continue
            best = None
            for k, pk in enumerate(pics):
                for dy in range(-24, 25):
                    for dx in (-16, -8, 0, 8, 16):
                        o = (gy + dy) * W + gx + dx
                        s = sum(abs(p - q) for p, q in zip(a, pk[o:o + 16]))
                        if best is None or s < best[0]:
                            best = (s, k, dy, dx)
            print(f'MB({(x0 + cx) // 16},{(y0 + ry) // 16}) row {yy}: best match picture {best[1]} dy={best[2]} dx={best[3]} sad={best[0]}')
