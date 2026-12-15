"""Transitive MMIO writes (mmio_flow.jsonl) in the call subtree of given EG functions (BL/BLX graph from eg.bin)."""
import struct, sys, bisect, csv, json, collections, pickle, os
K = os.path.dirname(os.path.abspath(__file__))
BASE = 0x10020000
G = os.path.join(K, 'callgraph.pkl')
if os.path.exists(G):
    starts, edges = pickle.load(open(G, 'rb'))
else:
    d = open(os.path.join(K, '..', 'eg.bin'), 'rb').read()
    funcs = sorted({int(r['addr'], 16) for r in csv.DictReader(open(os.path.join(K, '..', 'INDEX.csv'), encoding='utf-8', errors='replace')) if r['addr']})
    starts = funcs
    edges = collections.defaultdict(set)
    for o in range(0, len(d) - 4, 2):
        h1, h2 = struct.unpack_from('<HH', d, o)
        if (h1 & 0xf800) == 0xf000 and (h2 & 0xc000) == 0xc000:
            s = (h1 >> 10) & 1; j1 = (h2 >> 13) & 1; j2 = (h2 >> 11) & 1
            off = (s << 24) | ((1 - (j1 ^ s)) << 23) | ((1 - (j2 ^ s)) << 22) | ((h1 & 0x3ff) << 12) | ((h2 & 0x7ff) << 1)
            if s: off -= 1 << 25
            t = BASE + o + 4 + off
            if not (h2 & 0x1000): t &= ~3
        elif o % 4 == 0 and (struct.unpack_from('<I', d, o)[0] & 0x0f000000) == 0x0b000000 and (struct.unpack_from('<I', d, o)[0] >> 28) == 0xe:
            w = struct.unpack_from('<I', d, o)[0]; imm = w & 0xffffff
            if imm & 0x800000: imm -= 1 << 24
            t = BASE + o + 8 + imm * 4
        else:
            continue
        i = bisect.bisect_right(funcs, BASE + o) - 1
        if i >= 0 and BASE <= t < BASE + len(d):
            edges[funcs[i]].add(t)
    pickle.dump((starts, dict(edges)), open(G, 'wb'))
flow = collections.defaultdict(list)
for l in open(r'Z:\proshivka\emulator\reports\server-research\mmio_flow.jsonl', encoding='utf8'):
    r = json.loads(l)
    flow[int(r['func'], 16)].append(r)
roots = [int(a, 16) for a in sys.argv[1].split(',')]
depth = int(sys.argv[2]) if len(sys.argv) > 2 else 6
want = sys.argv[3].split(',') if len(sys.argv) > 3 else None
seen = {}
q = collections.deque((r, 0, [r]) for r in roots)
while q:
    f, dep, path = q.popleft()
    if f in seen or dep > depth: continue
    seen[f] = path
    for t in edges.get(f, ()):
        q.append((t, dep + 1, path + [t]))
out = collections.defaultdict(set)
for f, path in seen.items():
    for r in flow.get(f, []):
        a = r.get('addr_const')
        if not a: continue
        if want and not any(a.startswith(w) for w in want): continue
        out[int(a, 16)].add((hex(f), r['value'][:60], '>'.join(hex(x) for x in path[-4:])))
print('functions in subtree', len(seen))
for a in sorted(out):
    for x in sorted(out[a])[:3]:
        print(hex(a), x)
