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
 for o in offsets:w(audio+o,o)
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
   assert (page,c) in ((0x4281,3),(0x2c080,1))
   ret=clk if page==0x4281 else 0xfffffff0 if case=='map' else audio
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

  assert a==clk+40 and n==4 and (v&~0xc0)==0x31004110
  transitions.append(v)
 def rd(m,typ,a,n,v,ctx):
  if a>=audio:
   assert n==4 and r(clk+40)==0x31004110 and not r(clk+56)
   reads.append(a-audio)
  else:assert a-clk in (16,40,56)
 m.hook_add(UC_HOOK_INTR,trap)
 m.hook_add(UC_HOOK_MEM_WRITE,wr,begin=clk,end=audio+4095)
 m.hook_add(UC_HOOK_MEM_READ,rd,begin=clk,end=audio+4095)
 m.emu_start(entry,0,count=100000)
 assert result==[expect] and lines[0]=='status=%d IF0'%expect,(case,lines)
 assert reads==([] if expect else offsets)
 if case=='interrupt1':assert transitions==[0x31004190,0x310041d0]
 elif case in ('interrupt2','late','ok'):assert transitions==[0x31004190,0x31004110,0x31004190,0x310041d0]
 else:assert not transitions
 if not expect:assert [int(x,16) for x in lines[-1].split()]==offsets
 print('SIMULATED',case,lines[0],len(reads),'IF reads')
if __name__=='__main__':
 for case in ['map','clock','selector','gate','interrupt1','interrupt2','late','ok']:
  run(Path(sys.argv[1]),case,{'map':1,'ok':0}.get(case,9))
