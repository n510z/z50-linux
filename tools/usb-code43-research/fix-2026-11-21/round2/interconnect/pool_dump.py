# Dump literal pool region and find ldr references to specific pool entries.
import struct
path = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000
data = open(path, 'rb').read()

def rd(va, n=4):
    off = va - BASE
    return data[off:off+n]

def word(va):
    return struct.unpack_from('<I', data, va - BASE)[0]

print("== pool 0x10030100-0x10030700 ==")
for va in range(0x10030100, 0x10030700, 4):
    w = word(va)
    if w:
        print('  @0x%08X = 0x%08X' % (va, w))
