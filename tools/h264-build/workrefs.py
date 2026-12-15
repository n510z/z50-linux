import struct,pathlib,capstone
base=0x10020000
b=pathlib.Path('линукс/buildenv/work/eg.bin').read_bytes()
for i in range(0,len(b)-3,4):
 v,=struct.unpack_from('<I',b,i)
 if 0xc1d770c0<=v<=0xc1d77150:
  print(hex(i+base),hex(v))
