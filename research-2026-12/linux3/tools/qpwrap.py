"""Find MBs whose QP needs the modulo-52 wrap (pred + mb_qp_delta outside 0..51) and the MBs whose QP then
differs if a decoder clips instead of wrapping. usage: python -I qpwrap.py stream.264 picture [picture...]"""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location('cavlc', __file__.replace('qpwrap.py', 'cavlc.py'))
cv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cv)

pics = cv.load(sys.argv[1])
for k in map(int, sys.argv[2:]):
    sps, pps, nal = pics[k]
    pr = cv.Parser(sps, pps)
    res = pr.parse_slice(nal)
    d = cv.unescape(nal[1:])
    # slice qp
    wraps, clipdiff = [], []
    true_qp = clip_qp = None
    for mb in pr.mbs:
        if true_qp is None:
            true_qp = clip_qp = mb['qp'] - mb.get('dqp', 0) if mb['type'] != 'SKIP' else mb['qp']
        if 'dqp' in mb:
            raw = true_qp + mb['dqp']
            if raw < 0 or raw > 51:
                wraps.append((mb['mbx'], mb['mby'], true_qp, mb['dqp'], mb['qp']))
            true_qp = mb['qp']
            clip_qp = min(51, max(0, clip_qp + mb['dqp']))
        coded = mb['type'] != 'SKIP' and (mb.get('cbp', 0) or mb['type'] == 'I16')
        if clip_qp != true_qp and coded:
            clipdiff.append((mb['mbx'], mb['mby'], mb['type'], true_qp, clip_qp))
    print('picture', k, res['type'], 'wraps', len(wraps), 'coded MBs with clipped-QP mismatch', len(clipdiff))
    for w in wraps[:12]:
        print('   wrap at', w)
    for c in clipdiff[:12]:
        print('   mismatch', c)
