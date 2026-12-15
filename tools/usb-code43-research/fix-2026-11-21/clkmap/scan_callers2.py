# SPDX-License-Identifier: GPL-3.0-or-later
"""v2: recover r0/r1/r2 literal args at each helper call site (register copies tracked).
python -I scan_callers2.py"""
import re, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
eg = EG.read_bytes()

HELPERS = {
    0x101D9616: 'RAM_PD(bit=1)',
    0x101D961C: 'RAM_PD(bit=0)',
    0x101D95D2: 'RAM_PD_core',
    0x1020681A: 'CLKSTOP',
    0x101D9444: 'SEQ_OFF',
    0x101D94F8: 'SEQ_ON',
    0x101D9418: 'CLK_func',
}

MODULES = [
    (0x10020000, 0x10030000, 'hwboot'), (0x10030000, 0x10060000, 'kernel-a'),
    (0x10060000, 0x100A0000, 'kernel-b'), (0x100A0000, 0x100D0000, 'lib'),
    (0x100D0000, 0x100E0000, 'TG'), (0x100E0000, 0x10170000, 'app-a'),
    (0x10170000, 0x101C0000, 'app-b'), (0x101C0000, 0x10200000, 'svc-a'),
    (0x10200000, 0x10240000, 'svc-b'), (0x10240000, 0x10260000, 'keys/lcd'),
    (0x10260000, 0x1026A000, 'DISPLAY'), (0x1026A000, 0x10300000, 'app-c'),
    (0x10300000, 0x10330000, 'app-d'), (0x10330000, 0x10336000, 'SD'),
    (0x10336000, 0x10368000, 'usb2'), (0x10368000, 0x10370000, 'USB3'),
    (0x10370000, 0x10378000, 'usb3b'), (0x10378000, 0x10500000, 'drv-x'),
    (0x10500000, 0x11000000, 'late'),
]

def module_of(a):
    for lo, hi, n in MODULES:
        if lo <= a < hi:
            return n
    return '?'

def find_callers(tset):
    out = {t: [] for t in tset}
    for mode, state in ((CS_MODE_THUMB, 'thumb'), (CS_MODE_ARM, 'arm')):
        md = Cs(CS_ARCH_ARM, mode)
        md.skipdata = True
        for start in range(0, min(len(eg), 0x600000), 0x400000):
            data = eg[start:start + 0x400010]
            for ins in md.disasm_lite(data, BASE + start):
                addr, size, mnem, op = ins
                if mnem in ('bl', 'blx') and op.startswith('#'):
                    try:
                        t = int(op[1:], 16)
                    except ValueError:
                        continue
                    if t in tset:
                        out[t].append((addr, state))
    return out

def args_at(call_addr, state):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if state == 'thumb' else CS_MODE_ARM)
    md.skipdata = True
    lo = max(0, call_addr - BASE - 128)
    win = eg[lo:call_addr - BASE + 4]
    regs = {}
    def setv(r, v):
        regs[r] = v
    for ins in md.disasm_lite(win, BASE + lo):
        addr, size, mnem, op = ins
        if not op:
            continue
        try:
            if mnem in ('mov', 'movs', 'mov.w'):
                m = re.match(r'^(\w+), #(\w+)$', op)
                if m:
                    setv(m.group(1), int(m.group(2), 0)); continue
                m = re.match(r'^(\w+), (\w+)$', op)
                if m:
                    if m.group(2) in regs:
                        setv(m.group(1), regs[m.group(2)])
                    else:
                        regs.pop(m.group(1), None)
                    continue
            if mnem in ('movw', 'mov.w'):
                m = re.match(r'^(\w+), #(\w+)$', op)
                if m:
                    setv(m.group(1), int(m.group(2), 0)); continue
            if mnem in ('ldr', 'ldr.w') and op.startswith('r'):
                m = re.match(r'^(\w+), \[pc(?:, #(0x[0-9a-f]+|\d+))?\]', op)
                if m:
                    imm = int(m.group(2), 0) if m.group(2) else 0
                    pc = addr + (4 if state == 'thumb' else 8)
                    t = ((pc // 4) * 4) + imm if state == 'thumb' else pc + imm
                    if 0 <= t - BASE < len(eg):
                        setv(m.group(1), struct.unpack_from('<I', eg, t - BASE)[0])
                    else:
                        regs.pop(m.group(1), None)
                    continue
            if mnem in ('mvns', 'rsb') or op.startswith('r'):
                m = re.match(r'^(\w+), .*(\w+)$', op)
                if m and m.group(1) not in ('sp',):
                    pass
        except (ValueError, OverflowError):
            pass
    return tuple(regs.get('r%d' % i) for i in range(3))

def main():
    found = find_callers(set(HELPERS))
    rows = []
    for t in sorted(found):
        for a, state in found[t]:
            r0, r1, r2 = args_at(a, state)
            rows.append((a, t, r0, r1, r2, module_of(a)))
    out = Path(__file__).resolve().parent / 'callers2.txt'
    with out.open('w', encoding='utf8') as f:
        for a, t, r0, r1, r2, mod in rows:
            def fmt(v):
                return '%08x' % v if v is not None and v < 0x100000000 and v is not None else ('%d' % v if v is not None else '?')
            note = ''
            if t in (0x101D9616, 0x101D961C) and r1 is not None and r1 < 64:
                note = ' -> 0x04281058 bit%d (%s)' % (r1, 'set' if t == 0x101D9616 else 'clear')
            elif t == 0x1020681A and r1 is not None and r1 < 0x400:
                note = ' -> [0x%08x] bit%d (%s)' % (0x04280078 + ((r1 >> 5) & 7) * 4, r1 & 0x1F, 'on' if r2 == 1 else 'off')
            f.write('@%08x %s(%s) r0=%s r1=%s r2=%s %s%s\n' % (a, HELPERS[t], '%08x' % t, fmt(r0), fmt(r1), fmt(r2), mod, note))
    print(out)

if __name__ == '__main__':
    main()
