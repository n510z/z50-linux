import struct,pathlib,capstone
b=pathlib.Path('C:/tmp/z50-h264-build/eg-video.bin').read_bytes();base=0x10020000
md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB);md.skipdata=True
import sys
for a,z in [(int(sys.argv[1],0),int(sys.argv[2],0))]:
 for i in md.disasm(b[a-base:z-base],a):
  lit=''
  if '[pc, #' in i.op_str:
   n=int(i.op_str.split('[pc, #')[1].split(']')[0],0); u=((i.address+4)&~3)+n
   lit=f' = {int.from_bytes(b[u-base:u-base+4],"little"):#x}'
  print(f'{i.address:#x} {i.mnemonic} {i.op_str}{lit}')


