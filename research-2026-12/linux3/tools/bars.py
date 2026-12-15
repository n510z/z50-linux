import mmap, os, sys
W, H = 3840, 2160
top = [(235,128,128),(210,16,146),(170,166,16),(145,54,34),(106,202,222),(81,90,240),(41,240,110),(16,128,128)]
bot = top[::-1]
f = os.open('/tmp/mem', os.O_RDWR | os.O_SYNC)
y = mmap.mmap(f, W * H, offset=0xb1000000)
c = mmap.mmap(f, W * H // 2, offset=0xb17e9000)
def rows(bars):
    ly = b''.join(bytes([v[0]]) * 480 for v in bars)
    lc = b''.join(bytes([v[1], v[2]]) * 240 for v in bars)
    return ly, lc
ty, tc = rows(top); by, bc = rows(bot)
y[0:W * 1080] = ty * 1080; y[W * 1080:W * H] = by * 1080
c[0:W * 540] = tc * 540; c[W * 540:W * 1080] = bc * 540
print('bars written', flush=True)