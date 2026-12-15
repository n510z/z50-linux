from pathlib import Path
from struct import unpack_from,pack
b=Path('линукс/buildenv/work/eg.bin').read_bytes(); base=0x10020000
import sys
for arg in sys.argv[1:]:
 dest=int(arg,0)
 print('dest',hex(dest))
 for off in range(0,len(b)-4,2):
  a,w=unpack_from('<HH',b,off)
  if a&0xf800!=0xf000 or w&0xd000 not in (0xd000,0x9000):continue
  s=a>>10&1
  n=(s<<24)|((1^((w>>13)&1)^s)<<23)|((1^((w>>11)&1)^s)<<22)|((a&0x3ff)<<12)|((w&2047)<<1)
  if base+off+4+n-(s<<25)==dest:print('BL',hex(base+off))
 start=0
 while True:
  ix=b.find(pack('<I',dest|1),start)
  if ix<0:break
  print('PTR',hex(ix+base));start=ix+1

