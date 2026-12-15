# Find code that references literal words holding 0x1B110000/0x1B110040/0x19000000:
# scan thumb code for 'ldr rX, [pc, #imm]' whose resolved pool address contains
# the target word; print nearby instructions. Read-only.
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

path = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
data = open(path, 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.skipdata = True

TARGETS = {0x1B110000: 'EXS?', 0x1B110040: 'EXS+40 RAM_PD?', 0x1B11000C: 'EXS+0C SOFTRESET?',
           0x19000000: 'GPV0', 0x19003000: 'GPV USB3RIb', 0x2B100000: 'RES'}

# pass1: pool word -> list of vaddr
pools = {}
for off in range(0, len(data) - 3, 4):
    w = struct.unpack_from('<I', data, off)[0]
    if w in TARGETS:
        pools.setdefault(w, []).append(BASE + off)

pool_va = {}
for w, lst in pools.items():
    for va in lst:
        pool_va[va] = w

# pass2: scan thumb code chunks for ldr [pc,#imm] resolving into pool_va
# thumb ldr-literal: 01001rtt iiiiiiii (T1: imm*4 from (pc&~3))
res = {}
CH = 0x100000
for lo in range(0, len(data) - 2, 2):
    hw = data[lo] | (data[lo+1] << 8)
    if (hw >> 11) == 0x09:  # 01001 LDR literal
        rt = (hw >> 8) & 7
        imm = (hw & 0xFF) * 4
        pc = (BASE + lo + 4) & ~3
        tgt = pc + imm
        if tgt in pool_va:
            res.setdefault(pool_va[tgt], []).append(BASE + lo)


for w, lst in res.items():
    print('== target 0x%08X (%s): %d refs' % (w, TARGETS[w], len(lst)))
    for addr, mnem, op in lst[:12]:
        print('   ldr @0x%08X %s %s' % (addr, mnem, op))
