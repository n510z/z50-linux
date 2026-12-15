"""Luma MV derivation for P slices with a single reference (refIdx always 0), applied after cavlc.Parser.parse_slice.
compute(pr) -> dict addr -> list of (x4, y4, w4, h4, mvp, mv) per (sub)partition; also pr.mvgrid[(gx,gy)]."""

SUB = {0: [(0, 0, 2, 2)], 1: [(0, 0, 2, 1), (0, 1, 2, 1)], 2: [(0, 0, 1, 2), (1, 0, 1, 2)],
       3: [(0, 0, 1, 1), (1, 0, 1, 1), (0, 1, 1, 1), (1, 1, 1, 1)]}


def median(a, b, c):
    return a + b + c - min(a, b, c) - max(a, b, c)


def compute(pr):
    Wm = pr.W
    W4 = Wm * 4
    grid = {}  # (gx,gy) -> (ref, (mx,my)); present only once decoded
    out = {}

    def nb(gx, gy):
        if gx < 0 or gy < 0 or gx >= W4:
            return None
        return grid.get((gx, gy))

    def setp(gx, gy, w4, h4, ref, mv):
        for yy in range(h4):
            for xx in range(w4):
                grid[(gx + xx, gy + yy)] = (ref, mv)

    def pred(gx, gy, w4, h4, shape=None, part=0):
        A, B = nb(gx - 1, gy), nb(gx, gy - 1)
        C = nb(gx + w4, gy - 1)
        if C is None:
            C = nb(gx - 1, gy - 1)
        if shape == '16x8':
            if part == 0 and B and B[0] == 0:
                return B[1]
            if part == 1 and A and A[0] == 0:
                return A[1]
        if shape == '8x16':
            if part == 0 and A and A[0] == 0:
                return A[1]
            if part == 1 and C and C[0] == 0:
                return C[1]
        if B is None and C is None and A is not None:
            B = C = A
        N = [x if x else (-1, (0, 0)) for x in (A, B, C)]
        match = [x for x in N if x[0] == 0]
        if len(match) == 1:
            return match[0][1]
        return (median(N[0][1][0], N[1][1][0], N[2][1][0]), median(N[0][1][1], N[1][1][1], N[2][1][1]))

    for addr, mb in enumerate(pr.mbs):
        mbx, mby = addr % Wm, addr // Wm
        gx, gy = mbx * 4, mby * 4
        t = mb['type']
        parts = []
        if t == 'SKIP':
            A, B = nb(gx - 1, gy), nb(gx, gy - 1)
            if A is None or B is None or (A[0] == 0 and A[1] == (0, 0)) or (B[0] == 0 and B[1] == (0, 0)):
                mvp = (0, 0)
            else:
                mvp = pred(gx, gy, 4, 4)
            setp(gx, gy, 4, 4, 0, mvp)
            parts.append((0, 0, 4, 4, mvp, mvp))
        elif not t.startswith('P'):
            setp(gx, gy, 4, 4, -1, (0, 0))
        elif t == 'P16x16':
            mvp = pred(gx, gy, 4, 4)
            d = mb['mvd'][0]
            mv = (mvp[0] + d[0], mvp[1] + d[1])
            setp(gx, gy, 4, 4, 0, mv)
            parts.append((0, 0, 4, 4, mvp, mv))
        elif t in ('P16x8', 'P8x16'):
            for k in range(2):
                x4, y4, w4, h4 = (0, 2 * k, 4, 2) if t == 'P16x8' else (2 * k, 0, 2, 4)
                mvp = pred(gx + x4, gy + y4, w4, h4, t[1:], k)
                d = mb['mvd'][k]
                mv = (mvp[0] + d[0], mvp[1] + d[1])
                setp(gx + x4, gy + y4, w4, h4, 0, mv)
                parts.append((x4, y4, w4, h4, mvp, mv))
        else:  # P8x8 / P8x8ref0
            for i8 in range(4):
                bx, by = (i8 % 2) * 2, (i8 // 2) * 2
                for k, (sx, sy, w4, h4) in enumerate(SUB[mb['sub'][i8]]):
                    x4, y4 = bx + sx, by + sy
                    mvp = pred(gx + x4, gy + y4, w4, h4)
                    d = mb['mvd'][i8][k]
                    mv = (mvp[0] + d[0], mvp[1] + d[1])
                    setp(gx + x4, gy + y4, w4, h4, 0, mv)
                    parts.append((x4, y4, w4, h4, mvp, mv))
        out[addr] = parts
    pr.mvgrid = grid
    return out
