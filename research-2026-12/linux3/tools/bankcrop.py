import mmap, os, sys
# usage: bankcrop.py yaddr caddr x0 y0 w h out   (NV12 3840x2160 bank, writes Y crop then NV12 UV crop)
ya, ca = int(sys.argv[1], 16), int(sys.argv[2], 16)
x0, y0, w, h = map(int, sys.argv[3:7])
W = 3840
f = os.open('/tmp/mem', os.O_RDWR | os.O_SYNC)
ya0, ca0 = ya & ~0xfff, ca & ~0xfff
ym = memoryview(mmap.mmap(f, W * 2160 + 0x1000, offset=ya0))[ya - ya0:]
cm = memoryview(mmap.mmap(f, W * 1080 + 0x1000, offset=ca0))[ca - ca0:]
out = bytearray()
for r in range(y0, y0 + h):
    out += ym[r * W + x0: r * W + x0 + w]
for r in range(y0 // 2, (y0 + h) // 2):
    out += cm[r * W + x0: r * W + x0 + w]
open(sys.argv[7], 'wb').write(out)
print('crop', len(out), flush=True)
