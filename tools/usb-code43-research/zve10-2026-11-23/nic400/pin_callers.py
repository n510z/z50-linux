"""For each BL site to 0x101d91da, reconstruct r1 (index) and r2 (value) from preceding code."""
import struct, re, sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE = 0x10020000
cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
sites = [0x100bb084, 0x100dc424, 0x10110a44, 0x10110afe, 0x10285376, 0x10287842, 0x103317aa, 0x10370b50]
for site in sites:
    print(f'--- {site:#x}')
    for i in cs.disasm(src[site - 40 - BASE:site - BASE], site - 40):
        print(f'  {i.address:#x}: {i.mnemonic} {i.op_str}')
