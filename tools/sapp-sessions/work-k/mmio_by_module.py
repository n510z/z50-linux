"""Which MMIO blocks (literal pool words) each firmware module references. EG file offset = addr - 0x10020000."""
import bisect, csv, struct, sys, collections

IMG = r'../eg.bin'
IDX = r'../INDEX.csv'
BASE = 0x10020000
d = open(IMG, 'rb').read()
funcs = []
for r in csv.DictReader(open(IDX, encoding='utf-8', errors='replace')):
    try:
        funcs.append((int(r['addr'], 16), int(r['size'] or 0), r['module'], r['name']))
    except ValueError:
        pass
funcs.sort()
starts = [f[0] for f in funcs]


def owner(addr):
    i = bisect.bisect_right(starts, addr) - 1
    if i < 0:
        return None
    a, size, mod, name = funcs[i]
    # literal pools sit just after the function body
    return funcs[i] if addr < a + size + 0x200 else None


blocks = collections.defaultdict(collections.Counter)   # block -> module counts
fn_blocks = collections.defaultdict(set)
for o in range(0, len(d) - 3, 4):
    w = struct.unpack_from('<I', d, o)[0]
    if 0x18000000 <= w < 0x30000000:
        f = owner(BASE + o)
        if f:
            blk = w & 0xfffff000
            blocks[blk][f[2]] += 1
            fn_blocks[(f[0], f[3], f[2])].add(blk)

want = sys.argv[1:] or ['services/ptp']
for blk in sorted(blocks):
    mods = blocks[blk]
    hit = sum(v for m, v in mods.items() if any(m.startswith(w) for w in want))
    if hit:
        print(f'{blk:#010x}', dict(mods.most_common(6)))
