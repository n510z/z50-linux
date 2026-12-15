"""Linear capstone sweep over code range; collect every site whose computed value falls in [lo,hi]."""
import struct, sys, re
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE, END = 0x10020000, 0x10020000 + len(src)
args = [int(x, 16) for x in sys.argv[1:3]]
lo, hi = args if len(args) == 2 else (0x10330000, 0x10340000)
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
                if lo <= v <= hi:
                    hits.append((movw.get(parts[0], (0, 0))[1], f'movw/movt {parts[0]} = {v:#x} @ {i.address:#x}'))
            except ValueError: pass
    elif m.startswith('ldr') and '[pc, #' in ops:
        mm = re.search(r'#(0x[0-9a-fA-F]+|[0-9]+)\]', ops)
        if not mm:
            continue
        off = int(mm.group(1), 0)
        a = ((i.address + 4) & ~3) + off
        if BASE <= a < END:
            v = struct.unpack_from('<I', src, a - BASE)[0]
            if lo <= v <= hi:
                hits.append((i.address, f'ldr = {v:#x} (pool @{a:#x})'))
for addr, desc in hits:
    print(f'{addr:#x}: {desc}')
print('total', len(hits))
