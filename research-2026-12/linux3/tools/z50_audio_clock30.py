"""Isolate Nikon S70R 100dc3ba offline. No use of USB or physical registers."""
from z50_audio_trace30 import *
import re
def model():
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
 for addr in (0x100dc000,0x100d7000,0x100d8000,0x1018b000,0x1018c000,0x101bb000,0x101af000,0x101d9000,0x10172000,0x101ab000,0x1062b000,0x10633000,0x119ab000):
  u.mem_map(addr,4096,UC_PROT_READ|UC_PROT_EXEC)
  u.mem_write(addr,rom[addr-0x10020000:addr-0x10020000+4096])
 for a,n in [(0x20000000,0x10000),(0xc1800000,0x9000),(0xc1901000,8192),(0xc1d44000,4096),(0x04281000,8192),(0x2c080000,4096)]:u.mem_map(a,n)
 def w(a,v):u.mem_write(a,pack([v]))
 def r(a):return struct.unpack('<I',u.mem_read(a,4))[0]
 # ROM initialised data. Use a known physical capture to check the mapping.
 for a,n in [(0xc1803300,0x1500),(0xc1805a18,0x68),(0xc1806c74,0xe0)]:
  off=0x11d14298-0x10020000+(a-0xc1806c84)
  u.mem_write(a,rom[off:off+n])
 for j,k in enumerate(bo['codec'][1:5]):assert bytes(u.mem_read(k,32))==pack(bo['pin%d'%j][:8])
 w(0xc1800008,0x119ab598)
 for k in (0xc180341c,0xc1806c74,0xc1805a18,0xc1805a4c):
  assert r(k) in [78,232,264,265]
  w(0xc1901a08+4*r(k),k)
 u.mem_write(0xc1808b10,pack(bo['audioDriver']))
 for fname in ['clockgate.txt','clocks-after.txt']:
  for l in (d/fname).read_text().splitlines():
   if re.fullmatch('0428[0-9a-f]{4}:( [0-9a-f]{8})+',l):
    u.mem_write(int(l[:8],16),pack([int(x,16) for x in l[9:].split()]))
 events=[]
 def ctrl(u,pc,n,x):
  if pc not in (0x101af44a,0x101af410,0x10172f44,0x10172f3e,0x10172d3e,0x101ab99c,0x101ab9ac):return
  if pc==0x10172d3e:events.append(['delay',u.reg_read(UC_ARM_REG_R0)])
  u.reg_write(UC_ARM_REG_R0,0)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 def wr(u,k,a,n,v,x):
  if 0x4281000<=a<0x4283000 or 0x2c080000<=a<0x2c081000:
   events.append([hex(a),hex(v)])
 u.hook_add(UC_HOOK_MEM_WRITE,wr)
 u.hook_add(UC_HOOK_CODE,ctrl)
 call(u,0x100dc3ba,0,0)
 print(events)
 assert [x[1] for x in events if x[0]=='0x4281028']==['0x310041d0','0x310041d0','0x310041d0','0x31004190','0x31004110']
 (d/'pll-model.json').write_text(json.dumps(events,indent=1))
if __name__=='__main__':model()
