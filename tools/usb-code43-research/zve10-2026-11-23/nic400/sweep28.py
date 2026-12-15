"""Find ALL code references (ldr pools + movw/movt) into 0x28000000-0x280FFFFF across the whole EG image.
Output: site VA, value, and enclosing function hint (nearest preceding BL-cluster start unknown; just site)."""
import struct, sys, re
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE, END = 0x10020000, 0x10020000 + len(src)
LO, HI = 0x28000000, 0x28100000
cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
cs.skipdata = True
hits = []
movw = {}
for i in cs.disasm(src[0:END - BASE], BASE):
    m, ops = i.mnemonic, i.op_str
    if m == 'movw':
        parts = ops.split(', ')
        if len(parts) == 2 and parts[1].startswith('#'):
            try: movw[parts[0]] = (int(parts[1][1:], 0), i.address)
            except ValueError: pass
    elif m == 'movt':
        parts = ops.split(', ')
        if len(parts) == 2 and parts[1].startswith('#'):
            try:
                h = int(parts[1][1:], 0)
                v = (movw.get(parts[0], (0, 0))[0]) | (h << 16)
                if LO <= v <= HI:
                    hits.append((movw.get(parts[0], (0, 0))[1], v, 'movw/movt'))
            except ValueError: pass
    elif m.startswith('ldr') and '[pc, #' in ops:
        mm = re.search(r'#(0x[0-9a-fA-F]+|[0-9]+)\]', ops)
        if not mm:
            continue
        a = ((i.address + 4) & ~3) + int(mm.group(1), 0)
        if BASE <= a < END:
            v = struct.unpack_from('<I', src, a - BASE)[0]
            if LO <= v <= HI:
                hits.append((i.address, v, f'pool@{a:#x}'))
for addr, v, kind in sorted(hits):
    print(f'{addr:#x} = {v:#010x}  {kind}')
print('total', len(hits))
