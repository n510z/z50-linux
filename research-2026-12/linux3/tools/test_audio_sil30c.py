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

 clk,audio=0x610000,0x700000
 for addr in (clk,audio,0x800000):m.mem_map(addr,0x1000)
 m.reg_write(UC_ARM_REG_SP,0x800ff0)
 def w(a,v):m.mem_write(a,struct.pack('<I',v))
 def r(a):return struct.unpack('<I',m.mem_read(a,4))[0]
 w(clk+40,0x310041d0 if case!='clock' else 0)
 w(clk+16,0 if case=='selector' else 0x32000000)
 w(clk+56,0x100000 if case=='gate' else 0)
 offsets=[0x108,0x10c,0x110,0x114,0x118,0x140,0x148]
 initial=[0x200,0x4800000,0x82000000,0x10d0000,0,0,0]
 for o,v in zip(offsets,initial):w(audio+o,v)
 if case=='busy':w(audio+0x108,0x2200)
 fifo=[];config=[]
 transitions=[];reads=[];result=[];lines=[];pauses=[]
 def trap(m,no,ctx):
  op=m.reg_read(UC_ARM_REG_R7)
  a,b,c=[m.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
  if op==5:
   assert m.mem_read(a,9)==b'/dev/mem\x00'
   ret=4
  elif op==192:

   page=m.reg_read(UC_ARM_REG_R5)
   assert a==0 and b==4096 and m.reg_read(UC_ARM_REG_R4)==4
   assert (page,c) in ((0x4281,3),(0x2c080,3))
   ret=clk if page==0x4281 else 0xfffffff0 if case=='map' else audio
  elif op==263:
   w(b,10);w(b+4,0);ret=int(case=='timer')
  elif op==162:
   pauses.append(1)
   if case=='late' and len(pauses)==2:w(clk+56,0x200000)
   ret=int(case=='interrupt'+str(len(pauses)))
  elif op==4:
   lines.append(bytes(m.mem_read(b,c)).decode().strip());ret=c
  elif op==1:result.append(a);m.emu_stop();return
  else:raise ValueError(op)
  m.reg_write(UC_ARM_REG_R0,ret)
 def wr(m,typ,a,n,v,ctx):

  if a>=audio:
   assert r(clk+40)==0x31004110 and n==4
   off=a-audio
   if off==0x104:
    assert v==0 and r(audio+0x108)==(0x45002200 if fifo else 0x45000200) and r(audio+0x110)==0xc2000000
    fifo.append(v)
   else:
    assert off in [0x108,0x10c,0x110,0x114]
    if off==0x110:assert not v&0x20000000
    if off==0x108:assert not v&0x8000
    config.append(off)
   return
  assert a==clk+40 and n==4 and (v&~0xc0)==0x31004110
  transitions.append(v)
 def rd(m,typ,a,n,v,ctx):
  if a>=audio:
   assert n==4 and r(clk+40)==0x31004110 and not r(clk+56)
   assert a-audio in offsets
   if case=='delay' and a==audio+0x108 and r(a)==0x45002200 and len(reads)<120:
    w(a,0x45000200)
   if case=='delay' and a==audio+0x108 and len(reads)==120:w(a,0x45002200)
   if case=='stopped' and a==audio+0x108 and r(a)==0x45002200:w(a,0x45000200)
   if case=='blocked' and a==audio+0x108 and r(a)==0x45002200:w(a,0x45002000)
   if case=='reject' and a==audio+0x114 and r(a)==0xc3030000:w(a,0x43030000)
   reads.append(a-audio)
  else:assert a-clk in (16,40,56)
 m.hook_add(UC_HOOK_INTR,trap)
 m.hook_add(UC_HOOK_MEM_WRITE,wr,begin=clk,end=audio+4095)
 m.hook_add(UC_HOOK_MEM_READ,rd,begin=clk,end=audio+4095)
 m.emu_start(entry,0,count=32000000)
 assert result==[expect],(case,result,lines)
 assert len(fifo)==(4096 if case in ('ok','delay') else int(case in ['blocked','stopped','timer']))
 if expect in [9,1]:assert not reads and not config
 elif case=='busy':assert not config
 else:assert [r(audio+o) for o in offsets]==initial
 if case=='interrupt1':assert transitions==[0x31004190,0x310041d0]
 elif case in ('clock','map','selector','gate'):assert not transitions
 else:assert transitions==[0x31004190,0x31004110,0x31004190,0x310041d0]
 print('SIMULATED',case,expect,'writes of silence',len(fifo))
if __name__=='__main__':
 for case in ['map','clock','selector','gate','interrupt1','interrupt2','late','busy','reject','timer','stopped','delay','blocked','ok']:
  run(Path(sys.argv[1]),case,{'map':1,'ok':0,'busy':2,'reject':3,'timer':4,'stopped':4,'delay':0,'blocked':4}.get(case,9))
