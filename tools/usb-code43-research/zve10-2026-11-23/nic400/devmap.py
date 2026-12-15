"""Aggregate ALL device id registrations and gets via 0x101bbfb4/0x101bbf9e."""
import struct, sys, re
from collections import defaultdict
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE = 0x10020000
cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
cs.skipdata = True
TARGETS = (0x101bbfb4, 0x101bbf9e)
hw = struct.unpack_from(f'<{len(src) // 2}H', src, 0)
regs = defaultdict(list)
gets = defaultdict(list)
for i in range(len(hw) - 1):
    a, b = hw[i], hw[i + 1]
    if (a & 0xF800) != 0xF000 or (b & 0xD000) not in (0xD000, 0x9000):
        continue
    s = (a >> 10) & 1
    j1, j2 = (b >> 13) & 1, (b >> 11) & 1
    off = (s << 24) | ((1 - (j1 ^ s)) << 23) | ((1 - (j2 ^ s)) << 22) | ((a & 0x3FF) << 12) | ((b & 0x7FF) << 1)
    off -= s << 25
    site = BASE + 2 * i
    t = site + 4 + off
    if t not in TARGETS:
        continue
    # scan back 12 halfwords for a r0-loading instruction
    r0 = None
    for ins in cs.disasm(src[site - 12 - BASE:site - BASE], site - 12):
        if re.match(r'^r0, #', ins.op_str) and ins.mnemonic in ('movs', 'movw', 'mov.w', 'mov', 'ldr'):
            if ins.mnemonic == 'ldr' or not ins.op_str.startswith('r0, #'):
                continue
            try: r0 = int(ins.op_str.split('#')[1], 0)
            except ValueError: pass
    if r0 is not None and r0 < 0x400:
        (gets if t == 0x101bbfb4 else regs)[r0].append(site)
print('=== REGISTRATIONS (id -> sites) ===')
for k in sorted(regs):
    print(f'{k:#04x} reg: {len(regs[k])}', [hex(s) for s in regs[k][:6]])
print('=== GET counts by id (top 40) ===')
for k in sorted(gets, key=lambda k: -len(gets[k]))[:40]:
    print(f'{k:#04x} get: {len(gets[k])}')
print('total reg ids', len(regs), 'get ids', len(gets))
