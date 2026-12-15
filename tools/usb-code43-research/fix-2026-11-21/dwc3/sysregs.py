# SPDX-License-Identifier: GPL-3.0-or-later
"""Print nonzero words of a raw dump file. Usage: python -I sysregs.py FILE [FILE...]"""
import struct, sys

for path in sys.argv[1:]:
    print('===', path)
    b = open(path, 'rb').read()
    for i, v in enumerate(struct.unpack('<%dI' % (len(b)//4), b)):
        if v:
            print('  +%03x = 0x%08x' % (i*4, v))
