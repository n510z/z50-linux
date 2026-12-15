# scan stock dumps: list nonzero 32-bit words per page with offsets
import sys, os, glob

BASES = [
    r"Z:/proshivka/линукс/out/debug-s70l/pg-dump6",
    r"Z:/proshivka/линукс/out/debug-s70l/sys-dump5",
    r"Z:/proshivka/линукс/out/debug-s70l/sys-dump7",
]

def scan(path):
    data = open(path, 'rb').read()
    n = len(data) // 4
    words = []
    for i in range(n):
        w = int.from_bytes(data[i*4:i*4+4], 'little')
        if w != 0 and w != 0xFFFFFFFF:
            words.append((i*4, w))
    return words, len(data)

for base in BASES:
    for f in sorted(glob.glob(os.path.join(base, '*.bin'))):
        words, size = scan(f)
        name = os.path.basename(f)
        addr = int(name.split('_')[1].replace('.bin',''), 16)
        print('== %s @ 0x%08X (%d nonzero/zero-fill %d words)' % (name, addr, len(words), size//4))
        for off, w in words[:60]:
            print('   +0x%03X = 0x%08X' % (off, w))
        if len(words) > 60:
            print('   ... +%d more' % (len(words)-60))
