"""Decode A:\\PMRnn.BIN from nka/z50_play_meter.c v2 (PMT2, stock movie playback meter).

usage: python -I pmeter_decode.py PMR01.BIN [dump=N]
"""
import collections
import struct
import sys

HDR = struct.Struct('<16I')
REC = struct.Struct('<8I')
STATUS = ['partial (10 s save)', 'complete', 'stopped', 'buffer full']


def f32(u):
    return struct.unpack('<f', struct.pack('<I', u))[0]


def rate(ts):
    """frames/s over playing segments (split at gaps > 0.5 s)."""
    out, s0 = [], 0
    for i in range(1, len(ts) + 1):
        if i == len(ts) or ts[i] - ts[i - 1] > 500:
            n, dur = i - s0, ts[i - 1] - ts[s0]
            if n > 1:
                out.append((ts[s0] / 1000, ts[i - 1] / 1000, n, (n - 1) * 1000.0 / dur if dur else 0))
            s0 = i
    return out


def lch_report(lch):
    print(f'--- LCH (video layer) changes: {len(lch)} ---')
    cfgs = collections.Counter()
    for r in lch:
        sz, fmt, rs, st = r[2], r[5], r[6], r[7]
        cfgs[(sz, fmt, rs, st)] += 1
    for (sz, fmt, rs, st), n in cfgs.most_common(6):
        m1, n1, m2, n2 = rs & 0x1f, (rs >> 8) & 0x1f, (rs >> 16) & 0x1f, (rs >> 24) & 0x1f
        print(f'  size {sz & 0xffff}x{sz >> 16} IFMT={fmt & 0x1f} (LIDT0={fmt:#x}) stride={st & 0xffff} '
              f'resize={"bilinear" if st >> 31 else "thin"} H {m1}/{n1} V {m2}/{n2} DSV={(st >> 16) & 0x3fff}: {n} records')
    ys = collections.Counter(r[3] for r in lch)
    print(f'  frame Y addresses: {len(ys)} distinct:', ', '.join(f'{v:#x} ({n})' for v, n in ys.most_common(8)))
    fr, prev = [], None
    for r in lch:
        if r[3] != prev:
            fr.append(r[0])
        prev = r[3]
    print('  frames (LYSA changes):')
    for a, b, n, fps in rate(fr):
        print(f'    {a:.2f}..{b:.2f} s: {n} frames, {fps:.2f} fps')
    gaps = [b - a for a, b in zip(fr, fr[1:]) if b - a <= 500]
    hist = collections.Counter(g // 5 * 5 for g in gaps)
    print('  frame interval histogram (ms):', ', '.join(f'{k}:{v}' for k, v in sorted(hist.items())))


def main(path, dump=40):
    data = open(path, 'rb').read()
    h = HDR.unpack_from(data)
    magic, ver, nrec, events, movie, _, rejected, _, end, status, polls, maxgap = h[:12]
    if magic not in (0x32544d50, 0x33544d50):
        raise SystemExit('not a PMT2/PMT3 file')
    allr = [REC.unpack_from(data, HDR.size + i * REC.size) for i in range(nrec)]
    lch = [r for r in allr if r[1] == 0xffff]
    recs = [r for r in allr if r[1] != 0xffff]
    if lch:
        lch_report(lch)
    print(f'events={events} records={nrec} movie_events={movie} rejected={rejected}')
    print(f'run={end} ms status={STATUS[status]} polls={polls} max_poll_gap={maxgap} ms')
    dwh, sx, tc = h[12], h[13], h[14]
    print(f'first movie draw: target {dwh >> 16}x{dwh & 0xffff}, path scale x {f32(sx):.4f}, texture C {tc:#x}')
    mv = [r for r in recs if r[2]]
    if mv:
        sizes = collections.Counter(r[2] for r in mv)
        print('texture size:', ', '.join(f'{v >> 16}x{v & 0xffff} ({n})' for v, n in sizes.most_common()))
        ty = collections.Counter(r[3] for r in mv)
        print(f'texture Y: {len(ty)} distinct:', ', '.join(f'{v:#x} ({n})' for v, n in ty.most_common(8)))
        dy = collections.Counter(r[5] for r in mv)
        print(f'target Y: {len(dy)} distinct:', ', '.join(f'{v:#x} ({n})' for v, n in dy.most_common(8)))
        # a new frame = movie event whose texture address differs from the previous movie event
        fr, prev = [], None
        for r in mv:
            if r[3] != prev:
                fr.append(r[0])
            prev = r[3]
        print('frames by texture-address change:')
        for a, b, n, fps in rate(fr):
            print(f'  {a:.2f}..{b:.2f} s: {n} frames, {fps:.2f} fps')
        print('movie events (all):')
        for a, b, n, fps in rate([r[0] for r in mv]):
            print(f'  {a:.2f}..{b:.2f} s: {n} events, {fps:.2f} /s')
        gaps = [b - a for a, b in zip(fr, fr[1:]) if b - a <= 500]
        hist = collections.Counter(g // 5 * 5 for g in gaps)
        print('frame interval histogram (ms):', ', '.join(f'{k}:{v}' for k, v in sorted(hist.items())))
    jobs = collections.Counter((r[6] >> 8) & 255 for r in recs)
    print('job kinds over all events:', dict(jobs))
    print(f'first {dump} records: t slot tex_wh tex_y depth dst_y job a1')
    for r in recs[:dump]:
        print('  %6d %3d %08x %08x %5d %08x %08x %08x' % r)


if __name__ == '__main__':
    opts = dict(a.split('=', 1) for a in sys.argv[2:])
    main(sys.argv[1], int(opts.get('dump', '40')))