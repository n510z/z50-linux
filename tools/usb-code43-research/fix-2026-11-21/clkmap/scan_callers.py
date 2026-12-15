# SPDX-License-Identifier: GPL-3.0-or-later
"""Find all BL/BLX callers of EG clock/power helpers and recover the desc argument (r0).
Read-only. Output: caller tables grouped by module. python -I scan_callers.py"""
import re, struct, sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000

HELPERS = {
    0x101D9616: 'RAM_PD_ON',
    0x101D961C: 'RAM_PD_OFF',
    0x101D95D2: 'RAM_PD_core',
    0x1020681A: 'CLKSTOP',
    0x10206780: 'CLKSTOP_v?',
    0x10206782: 'CLKSTOP_v2?',
    0x10206826: 'CLKSTOP_rel?',
    0x101D9444: 'SEQ_OFF',
    0x101D94F8: 'SEQ_ON',
    0x101D9418: 'CLK_func',
    0x101D95A6: 'GPIO_IRQ_mask',
    0x101D91DA: 'PIN_func',
    0x1002C300: 'early_DDR',
}

MODULES = [
    (0x10020000, 0x10030000, 'hwboot/early'),
    (0x10030000, 0x10060000, 'kernel-core-a'),
    (0x10060000, 0x100A0000, 'kernel-core-b'),
    (0x100A0000, 0x100D0000, 'core/lib'),
    (0x100D0000, 0x100E0000, 'TG'),
    (0x100E0000, 0x10170000, 'app/codec'),
    (0x10170000, 0x101C0000, 'services-a'),
    (0x101C0000, 0x10200000, 'services-b/codec'),
    (0x10200000, 0x10240000, 'misc/net'),
    (0x10240000, 0x10260000, 'keys/lcd-ctl'),
    (0x10260000, 0x1026A000, 'DISPLAY'),
    (0x1026A000, 0x10300000, 'app-a'),
    (0x10300000, 0x10330000, 'app-b'),
    (0x10330000, 0x10336000, 'SD/host'),
    (0x10336000, 0x10368000, 'usb2/hif'),
    (0x10368000, 0x10370000, 'USB3'),
    (0x10370000, 0x10500000, 'other-drivers'),
    (0x10500000, 0x11000000, 'late'),
]

def module_of(addr):
    for lo, hi, name in MODULES:
        if lo <= addr < hi:
            return name
    return '?%08x' % addr

def find_callers(target_set):
    eg = EG.read_bytes()
    out = {t: [] for t in target_set}
    for mode, state in ((CS_MODE_THUMB, 'thumb'), (CS_MODE_ARM, 'arm')):
        md = Cs(CS_ARCH_ARM, mode)
        md.skipdata = True
        chunk = 0x400000
        for start in range(0, min(len(eg), 0x600000), chunk):
            data = eg[start:start + chunk + 0x10]
            for ins in md.disasm_lite(data, BASE + start):
                addr, size, mnem, op = ins
                if mnem in ('bl', 'blx') and op.startswith('#'):
                    try:
                        t = int(op[1:], 16)
                    except ValueError:
                        continue
                    if t in target_set:
                        out[t].append((addr, state, mnem))
    return out

def recover_r0(eg, call_addr, state):
    """Disassemble the window before the call, return last known r0 literal."""
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if state == 'thumb' else CS_MODE_ARM)
    md.skipdata = True
    start = max(0, call_addr - BASE - 96)
    win = eg[start:call_addr - BASE + 4]
    r0 = None
    for ins in md.disasm_lite(win, BASE + start):
        addr, size, mnem, op = ins
        m = re.match(r'^r0(?:, (.*))?$', op or '')
        if mnem in ('mov', 'mov.w') and op:
            mm = re.match(r'^r0, #(\w+)$', op)
            if mm:
                try:
                    r0 = int(mm.group(1), 0)
                except ValueError:
                    pass
            mm = re.match(r'^r0, (\w+)$', op)
            if mm:
                pass
        elif mnem in ('ldr', 'ldr.w') and op and op.startswith('r0, [pc'):
            mm = re.match(r'^r0, \[pc(?:, #(0x[0-9a-f]+|\d+))?\]', op)
            if mm:
                imm = int(mm.group(1), 0) if mm.group(1) else 0
                t = addr + (4 if state == 'thumb' else 8) + imm
                if 0 <= t - BASE < len(eg):
                    r0 = struct.unpack_from('<I', eg, t - BASE)[0]
        elif mnem == 'movw' and op and op.startswith('r0, #'):
            mm = re.match(r'^r0, #(\w+)$', op)
            if mm:
                try:
                    r0 = int(mm.group(1), 0)
                except ValueError:
                    pass
        elif mnem in ('bl', 'blx') and addr < call_addr - BASE + BASE and addr != call_addr:
            pass
    return r0

def main():
    eg = EG.read_bytes()
    tgt = set(HELPERS) | {0x10368E8A, 0x1036941E, 0x103693F6, 0x103693FA, 0x103303C2, 0x10330770, 0x10330786, 0x10330794, 0x1033175E, 0x103697CA}
    found = find_callers(tgt)
    lines = []
    for t in sorted(found):
        callers = found[t]
        if not callers:
            continue
        lines.append('HELPER %08x %s: %d callers' % (t, HELPERS.get(t, ''), len(callers)))
        for a, state, mnem in callers:
            r0 = recover_r0(eg, a, state)
            desc = r0 if r0 is not None else None
            extra = ''
            if desc is not None and t in (0x101D9616, 0x101D961C, 0x101D95D2):
                reg = '0x04281058' if ((desc >> 16) & 0xF) == 0 else '0x0428105C'
                extra = ' -> %s bit%d' % (reg, desc & 0xFF)
            elif desc is not None and t in (0x1020681A, 0x10206780, 0x10206782, 0x10206826):
                reg = 0x04280078 + ((desc >> 5) & 0x1F) * 4
                extra = ' -> [0x%08x] bit%d' % (reg, desc & 0x1F)
            lines.append('  @%08x %s r0=%s %s%s' % (a, state, '%08x' % desc if desc is not None else '????',
                                                    module_of(a), extra))
    outp = Path(__file__).resolve().parent / 'callers.txt'
    outp.write_text('\n'.join(lines) + '\n', encoding='utf8')
    print('\n'.join(lines))

if __name__ == '__main__':
    main()
