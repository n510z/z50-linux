import sys
from collections import Counter
sys.argv = [sys.argv[0]] + sys.argv[1:]
import importlib.util
spec = importlib.util.spec_from_file_location('cavlc', __file__.replace('badmbs.py', 'cavlc.py'))
cv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cv)

path, k = sys.argv[1], int(sys.argv[2])
bad = [tuple(map(int, a.split(','))) for a in sys.argv[3:]]
sps, pps, nal = cv.load(path)[k]
pr = cv.Parser(sps, pps)
print(pr.parse_slice(nal))
W = pr.W


def feat(mb):
    f = [mb['type']]
    if mb['type'] == 'I16':
        f.append(mb['i16pred'])
    f.append('cbp=%d/%d' % (mb.get('cbp', 0) & 15, mb.get('cbp', 0) >> 4))
    f.append('t8=%d' % mb.get('t8x8', 0))
    f.append('esc' if mb.get('escapes') else '')
    f.append('pfx%d' % mb.get('max_prefix', 0))
    return ' '.join(x for x in f if x)


for (x, y) in bad:
    mb = pr.mbs[y * W + x]
    show = {kk: v for kk, v in mb.items() if kk not in ('dc', 'nnz', 'bits', 'addr')}
    print('BAD', (x, y), show, 'nnz', mb.get('nnz'))
    for nx, ny, nm in ((x - 1, y, 'A'), (x, y - 1, 'B'), (x + 1, y - 1, 'C')):
        n = pr.mbs[ny * W + nx]
        print('    ', nm, (nx, ny), feat(n), 'qp', n.get('qp'))
c = Counter()
cb = Counter()
for mb in pr.mbs:
    if mb['type'] == 'SKIP':
        continue
    fe = feat(mb)
    if (mb['mbx'], mb['mby']) in bad:
        cb[fe] += 1
    else:
        c[fe] += 1
print('BAD features', cb.most_common())
print('GOOD features', c.most_common(40))
