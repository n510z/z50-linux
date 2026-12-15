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
 g,s,clk=0x600000,0x700600,0x610000
 for addr in (g,clk,s-0x600,0x800000):m.mem_map(addr,0x1000)
 m.reg_write(UC_ARM_REG_SP,0x800ff0)
 def w(a,v):m.mem_write(a,struct.pack('<I',v))
 def r(a):return struct.unpack('<I',m.mem_read(a,4))[0]
 reset={8:0,12:33,16:0x1f00,24:0,28:0,52:0x800000,56:0,76:8}
 for k,v in reset.items():w(s+k,v)
 w(g+20,0x401);w(g+0x114,1);w(g+0x128,0 if case=='pins' else 0x140);w(g+0x228,0x140)
 w(s+20,0x2c);w(s+32,int(case=='busy'));w(s+72,16)
 if case=='unknown':w(s+8,0x12)
 w(clk+40,0x310041d0 if case!="clock" else 0);w(clk+16,0x32000000)
 transitions=[];fifo=[]
 tx=[0x800f,0];cfg=[0x202,2,0x5e,32]
 expected={'timeout':tx[:1],'absent':tx,'present':tx*2,'zero':tx+cfg+tx,'enabled':tx+cfg+tx*2,'unstable':tx+cfg+tx*2,'pair_failure':tx+cfg[:2]}.get(case,[])
 data=[];cs=[];writes=[];result=[];lines=[]
 def trap(m,no,ctx):
  op=m.reg_read(UC_ARM_REG_R7)
  a,b,c=[m.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
  if op==5:
   assert m.mem_read(a,9)==b'/dev/mem\x00'
   ret=4
  elif op==192:
   assert a==0 and b==4096 and c==3 and m.reg_read(UC_ARM_REG_R4)==4
   ret={0x4281:clk,0x4282:g,0x2c0a0:s-0x600}[m.reg_read(UC_ARM_REG_R5)]
  elif op==162:ret=int(case=='interrupt')
  elif op==4:
   lines.append(bytes(m.mem_read(b,c)).decode().strip());ret=c
  elif op==1:result.append(a);m.emu_stop();return
  else:raise ValueError(op)
  m.reg_write(UC_ARM_REG_R0,ret)
 def wr(m,typ,a,n,v,ctx):
  writes.append(a);assert n==4
  if a==clk+40:
   transitions.append(v)
   assert v&~0xc0==0x31004110
  elif a==g+20:
   assert v in (65536,65537)
   cs.append(v&1)
  elif a==s:
   assert r(clk+40)==0x31004110 and cs[-1]==0 and r(s+60)==1
   data.append(v)
   assert v==expected[len(data)-1]
   if case!='timeout' and not (case=='pair_failure' and len(data)>2):
    val=0
    if len(data)%2==0 and data[-2]==0x800f:
     if case=='absent':val=0xffff
     if case=='present' or (case=='enabled' and len(data)>6) or (case=='unstable' and len(data)==8):val=0x6243
    fifo.append(val)
    w(s+20,12)
  elif a==s+60:assert v in (0,1)
  else:assert a-s in reset
 def rd(m,typ,a,n,v,ctx):
  if a==s+4:
   w(s+4,fifo.pop(0));w(s+20,12 if fifo else 0x2c)
  if a==g+20 and cs:w(g+20,0x400|cs[-1])
 m.hook_add(UC_HOOK_INTR,trap)
 m.hook_add(UC_HOOK_MEM_WRITE,wr,begin=g,end=s+0x9ff)
 m.hook_add(UC_HOOK_MEM_READ,rd,begin=g,end=s+0x9ff)
 m.emu_start(entry,0,count=2000000)
 assert result==[expect] and lines[0].startswith('status=%s '%expect),(case,result,lines)
 if case=='interrupt':assert transitions==[0x31004190,0x310041d0] and not data
 elif expect in (2,3,4,9):assert not writes
 else:
  assert transitions==[0x31004190,0x31004110,0x31004190,0x310041d0]
  assert data==expected and cs==[0,1]*((len(expected)+1)//2)
  assert all(r(s+k)==v for k,v in reset.items()) and not r(s+60)
  assert r(g+20)==0x401
  if not expect:assert lines[0]=='status=0 id=6243'
 print('SIMULATED',case,lines[0])
if __name__=='__main__':
 for case,expected in [('clock',9),('interrupt',9),('pins',2),('busy',3),('unknown',4),('timeout',6),('absent',7),('present',0),('zero',7),('enabled',0),('unstable',7),('pair_failure',6)]:
  run(Path(sys.argv[1]),case,expected)
