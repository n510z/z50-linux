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
 fifo=[];words=[];cs=[];lines=[];result=[];sent=[];tones=[];durations=[];waiting=[]
 state={0xf:0x6243,0x31:16,0x6e:2,8:0x9c4,0x33:3,5:24,0x1b:16,0x38:0x4506,0x9b:12,0x9c:57,0x9f:50,0x17:0x100,0x30:0x8027}
 if case=='restart':state[0x38]=0x2506
 if case=='absent':state[15]=0
 if case=='already':state[0x1a]=0x190
 if case=='no_sensor':state[0x30]=0
 if case=='hot':state[0x2f]=1
 initial=state.copy()
 def trap(m,no,ctx):
  op=m.reg_read(UC_ARM_REG_R7)
  a,b,c=[m.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
  if op==5:
   assert m.mem_read(a,9)==b'/dev/mem\x00'
   ret=4
  elif op==192:
   assert a==0 and b==4096 and c==3 and m.reg_read(UC_ARM_REG_R4)==4
   ret={0x4282:g,0x2c0a0:s-0x600}[m.reg_read(UC_ARM_REG_R5)]
  elif op==162:
   assert r(a)==0 and r(a+4)<=600000000
   ret=0
   if state[0x6e]&1:
    assert r(a+4)==170000000
    durations.append((len(tones),r(a+4)))
    if case=='interrupt':ret=1
   elif state[0x31]==0xc4:waiting.append(r(a+4)//1000000)
  elif op==4:
   lines.append(bytes(m.mem_read(b,c)).decode().strip());ret=c
  elif op==1:result.append(a);m.emu_stop();return
  else:raise ValueError(op)
  m.reg_write(UC_ARM_REG_R0,ret)
 def wr(m,typ,a,n,v,ctx):
  assert n==4
  if a==g+20:
   assert v in (65536,65537)
   if v==65536:words.clear()
   cs.append(v&1)
  elif a==s:
   assert cs[-1]==0 and r(s+60)==1
   words.append(v);assert len(words)<=2
   rx=0
   if len(words)==2:
    k=words[0]
    if k&0x8000:
     assert v==0
     rx=state.get(k&32767,0)
     if case=='fault' and k==0x8033 and sent and sent[-1]==(0x33,0x42):rx=0
     if case=='thermal' and k==0x802f and tones:rx=1
    else:
     assert k in [0x6e,0x31,0x28,0x1a,0x33,0x30,0x17,0x19,0x1c,8,0x9b,0x9c,0x9f]
     sent.append((k,v))
     if k!=28 or not (state[8]&32):state[k]=v&255 if k==0x28 else v
     if k==0x6e and v&1:
      assert v in (0xe3,0xe5) and state[0x28]==0x6f and state[0x31]==0xc4
      assert state[0x1a]==0x190 and state[0x30]&2 and state[5]&8
      tones.append(v)
   if case!='timeout':
    fifo.append(rx);w(s+20,12)
  elif a==s+60:assert v in (0,1)
  else:assert a-s in reset
 def rd(m,typ,a,n,v,ctx):
  if a==s+4:
   w(s+4,fifo.pop(0));w(s+20,12 if fifo else 0x2c)
  if a==g+20 and cs:w(g+20,0x400|cs[-1])
 m.hook_add(UC_HOOK_INTR,trap)
 m.hook_add(UC_HOOK_MEM_WRITE,wr,begin=g,end=s+0x9ff)
 m.hook_add(UC_HOOK_MEM_READ,rd,begin=g,end=s+0x9ff)
 m.emu_start(entry,0,count=22000000)
 assert result==[expect],(case,result,lines)
 assert all(state[k]==initial.get(k,0) for k in state)
 if case not in ('pins','busy','unknown'):
  assert all(r(s+k)==v for k,v in reset.items()) and not r(s+60)
  assert r(g+20)==0x401
 if not expect:
  assert tones==[0xe3,0xe5,0xe5,0xe5] and lines[0].startswith('00000000 00000004 00000001')
  assert [i for i,n in durations]==[1,1,1,1,1,2,3,4]
  assert waiting==[500,500,550,230,230,600],waiting
  assert [v for k,v in sent if k==0x31].count(0xc4)==1
 if case in ('absent','timeout','pins','unknown','busy','already','hot'):assert not sent
 print('SIMULATED',case,lines[0])
if __name__=='__main__':
 for case,expected in [('pins',1),('busy',1),('unknown',1),('timeout',7),('absent',7),('already',5),('hot',5),('no_sensor',5),('fault',4),('interrupt',3),('thermal',2),('present',0),('restart',0)]:
  run(Path(sys.argv[1]),case,expected)
