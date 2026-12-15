"""Count inter partitions whose luma reference rows (incl. 6-tap margin) reach outside MB rows [cur-1, cur+1].
usage: python -I mvspan.py stream.264 [maxpics]"""
import importlib.util
import sys
from collections import Counter


def load(name):
    spec = importlib.util.spec_from_file_location(name, __file__.replace('mvspan.py', name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cv, mvp = load('cavlc'), load('mvpred')
pics = cv.load(sys.argv[1])
n = min(len(pics), int(sys.argv[2])) if len(sys.argv) > 2 else len(pics)
tot = Counter()
worst_pics = []
for k in range(1, n):
    sps, pps, nal = pics[k]
    if nal[0] & 0x1f == 5:
        continue
    pr = cv.Parser(sps, pps)
    pr.parse_slice(nal)
    parts = mvp.compute(pr)
    c = Counter()
    for addr, pl in parts.items():
        ay = addr // pr.W
        for (x4, y4, w4, h4, p_, mv) in pl:
            top = ay * 16 + y4 * 4 + (mv[1] >> 2) - (2 if mv[1] & 3 else 0)
            bot = ay * 16 + y4 * 4 + h4 * 4 - 1 + (mv[1] >> 2) + (3 if mv[1] & 3 else 0)
            lo, hi = top // 16 - ay, bot // 16 - ay
            c['parts'] += 1
            if lo <= -2:
                c['up2+'] += 1
            if hi >= 2:
                c['down2+'] += 1
            c['maxup'] = max(c['maxup'], -(mv[1] >> 2))
            c['maxdown'] = max(c['maxdown'], (mv[1] + 3) >> 2)
            c['maxabsx'] = max(c['maxabsx'], abs(mv[0]) >> 2)
    for key in ('parts', 'up2+', 'down2+'):
        tot[key] += c[key]
    for key in ('maxup', 'maxdown', 'maxabsx'):
        tot[key] = max(tot[key], c[key])
    if c['up2+'] or c['down2+']:
        worst_pics.append((k, c['up2+'], c['down2+']))
print(sys.argv[1], 'P pictures', n - 1, dict(tot))
print('pictures with out-of-window refs:', len(worst_pics), worst_pics[:15])
