# SPDX-License-Identifier: GPL-3.0-or-later
"""Disassemble EG firmware (Thumb) with literal-pool annotation.
Usage: python -I dis.py VA_HEX N_INSTRUCTIONS [arm]
python -I dis.py 101d94f8 60"""
import re, struct, sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM

EG = Path(r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi")
BASE = 0x10020000
eg = EG.read_bytes()

va = int(sys.argv[1], 16)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
mode = CS_MODE_ARM if len(sys.argv) > 3 and sys.argv[3] == 'arm' else CS_MODE_THUMB
md = Cs(CS_ARCH_ARM, mode)
md.skipdata = True

off = va - BASE
data = eg[off:off + n * 8 + 64]
regs = {}
for ins in md.disasm(data, va):
    line = '%08x  %-12s %s %s' % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str)
    note = ''
    if ins.mnemonic in ('ldr', 'ldr.w') and '[pc' in ins.op_str:
        m = re.match(r'^(\w+), \[pc(?:, #(0x[0-9a-f]+|\d+))?\]', ins.op_str)
        if m:
            imm = int(m.group(2), 0) if m.group(2) else 0
            t = ins.address + 4 + imm
            if 0 <= t - BASE < len(eg):
                val = struct.unpack_from('<I', eg, t - BASE)[0]
                regs[m.group(1)] = val
                note = '; pool@%08x = %08x' % (t, val)
    elif ins.mnemonic in ('mov', 'mov.w', 'movs') and '#' in ins.op_str:
        m = re.match(r'^(\w+), #(\w+)$', ins.op_str)
        if m:
            try:
                regs[m.group(1)] = int(m.group(2), 0)
            except ValueError:
                pass
    elif ins.mnemonic == 'movw' and '#' in ins.op_str:
        m = re.match(r'^(\w+), #(\w+)$', ins.op_str)
        if m:
            try:
                regs[m.group(1)] = int(m.group(2), 0)
            except ValueError:
                pass
    elif ins.mnemonic == 'str' and '[r' in ins.op_str:
        m = re.match(r'^(\w+), \[(\w+)(?:, #(0x[0-9a-f]+|\d+|-\d+))?\]', ins.op_str)
        if m and m.group(2) in regs:
            rv = regs[m.group(2)]
            if m.group(3):
                try:
                    rv += int(m.group(3), 0)
                except ValueError:
                    rv = None
            if rv is not None:
                vv = regs.get(m.group(1))
                note = '; WRITE [%08x] = %s' % (rv, '%08x' % vv if vv is not None else '?')
    elif ins.mnemonic in ('bl', 'blx') and ins.op_str.startswith('#'):
        note = '; call ' + ins.op_str
    print(line + note)
