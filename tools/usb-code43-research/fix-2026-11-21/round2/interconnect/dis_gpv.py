# Disassemble regions around GPV references. Read-only.
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

path = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
data = open(path, 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.skipdata = True

REGIONS = [
    (0x10B39780, 0x10B39900),
    (0x10B3AA60, 0x10B3AB80),
    (0x10BEAC80, 0x10BEAE00),
]
for lo, hi in REGIONS:
    print('==== region 0x%08X-0x%08X ====' % (lo, hi))
    off = lo - BASE
    for ins in md.disasm_lite(data[off:off + (hi - lo)], lo):
        addr, size, mnem, op = ins
        print('  0x%08X  %s %s' % (addr, mnem, op))
    print()
