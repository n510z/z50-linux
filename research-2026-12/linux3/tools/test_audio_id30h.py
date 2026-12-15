"""Exercise the ARM Linux diagnostic on simulated pages only."""
from pathlib import Path
import struct,sys
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_INTR,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.arm_const import *
def run(path,case,expect):
 raw=path.read_bytes()
 assert raw[:6]==b'\x7fELF\x01\x01' and struct.unpack_from('<H',raw,18)[0]==40
 entry,offset=struct.unpack_from('<II',raw,24)
 size,count=struct.unpack_from('<HH',raw,42)
 m=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 m.mem_map(0x10000,0x400000)
 for j in range(count):
  kind,p,v,_,length,sz=struct.unpack_from('<6I',raw,offset+size*j)
  if kind==1:
   assert 0x10000<=v<=0x410000-sz
   m.mem_write(v,raw[p:p+length])
 g,s=0x600000,0x700600
 for addr in (g,s-0x600,0x800000):m.mem_map(addr,0x1000)
 m.reg_write(UC_ARM_REG_SP,0x800ff0)
 def w(a,v):m.mem_write(a,struct.pack('<I',v))
 def r(a):return struct.unpack('<I',m.mem_read(a,4))[0]
 reset={8:0,12:33,16:0x1f00,24:0,28:0,52:0x800000,56:0,76:8}
 for k,v in reset.items():w(s+k,v)
 w(g+20,0x401);w(g+0x114,1);w(g+0x128,0 if case=='pins' else 0x140);w(g+0x228,0x140)
 w(s+20,0x2c);w(s+32,int(case=='busy'));w(s+72,16)
 if case=='unknown':w(s+8,0x12)
 regs=[15, 15, 4, 5, 6, 7, 8, 9, 10, 11, 14, 25, 26, 27, 28, 30, 40, 41, 49, 51, 56, 94, 99, 105, 106, 107, 108, 110, 124, 125, 126, 129, 513, 514, 517, 15]
 want=[v for k in regs for v in (32768|k,0)]
 data=[];cs=[];writes=[];result=[];lines=[]
 def trap(m,no,ctx):
  op=m.reg_read(UC_ARM_REG_R7)
  a,b,c=[m.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
  if op==5:
   assert m.mem_read(a,9)==b'/dev/mem\x00'
   ret=4
  elif op==192:
   assert a==0 and b==4096 and c==3 and m.reg_read(UC_ARM_REG_R4)==4
   ret={0x4282:g,0x2c0a0:s-0x600}[m.reg_read(UC_ARM_REG_R5)]
  elif op==4:
   lines.append(bytes(m.mem_read(b,c)).decode().strip());ret=c
  elif op==1:result.append(a);m.emu_stop();return
  else:raise ValueError(op)
  m.reg_write(UC_ARM_REG_R0,ret)
 def wr(m,typ,a,n,v,ctx):
  writes.append(a);assert n==4
  if a==g+20:
   assert v in (65536,65537)
   cs.append(v&1)
  elif a==s:
   assert cs[-1]==0 and r(s+60)==1
   data.append(v)
   assert v==want[len(data)-1]
   if case!='timeout':
    w(s+4,0 if len(data)%2 else 0xffff if case=='absent' else 0x6243 if data[-2]==0x800f else data[-2]&32767)
    w(s+20,12)
  elif a==s+60:assert v in (0,1)
  else:assert a-s in reset
 def rd(m,typ,a,n,v,ctx):
  if a==s+4:w(s+20,0x2c)
  if a==g+20 and cs:w(g+20,0x400|cs[-1])
 m.hook_add(UC_HOOK_INTR,trap)
 m.hook_add(UC_HOOK_MEM_WRITE,wr,begin=g,end=s+0x9ff)
 m.hook_add(UC_HOOK_MEM_READ,rd,begin=g,end=s+0x9ff)
 m.emu_start(entry,0,count=6000000)
 assert result==[expect] and lines[0].startswith('status=%s '%expect),(case,result,lines)
 if expect in (2,3,4):assert not writes
 else:
  assert cs==([0,1] if expect else [0,1]*len(regs))
  assert all(r(s+k)==v for k,v in reset.items()) and not r(s+60)
  assert r(g+20)==0x401
  if not expect:assert data==want and lines[0]=='status=0 id=6243'
 if not expect:assert lines[2:]==['%08x %08x'%(k,0x6243 if k==15 else k) for k in regs]
 print('SIMULATED',case,lines[0])
if __name__=='__main__':
 for case,expected in [('pins',2),('busy',3),('unknown',4),('timeout',6),('absent',7),('present',0)]:
  run(Path(sys.argv[1]),case,expected)
