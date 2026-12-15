DMA=0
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
 audio=0x620000
 m.mem_map(audio,4096)
 if0={0x214:0xc3030000 if case=="if1busy" else 0x10d0000,0x108:512,0x10c:0x4800000,0x110:0x82000000,0x114:0x10d0000,0x118:0,0x140:0,0x148:0}
 for o,v in if0.items():w(audio+o,v)
 state.update({0x6b:0x13f,0x6d:0,0xa:192,0xb:192,0x248:0x3f,7:10,0x9d:0x180,0xa0:24,0xa1:125,0xa2:8,0x231:32 if case=='stale' else 0})
 state.update({0x81:1,0x202:2,0x5e:32,0x7c:9})
 initial=state.copy();ticks=[];music=[];reads=[];dma=[];dmastate=[]
 if case=='cold':state[0x202]=0;state[0x7c]=0
 def trap(m,no,ctx):
  op=m.reg_read(UC_ARM_REG_R7)
  a,b,c=[m.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
  if op==97:assert (a,b)==(0,0) and (c==0xfffffff8 or (c==0 and dmastate==['start']));ret=0
  elif op==242:
   assert a==0 and b==4
   w(c,3);ret=4
  elif op==241:
   assert a==0 and b==4 and r(c) in (2,3)
   ret=0
  elif op==55:
   assert (a,b)==(0,4) and (c==2048 or (c==0 and dmastate==['start']))
   ret=0
  elif op==33:
   assert bytes(m.mem_read(a,23))==b'/run/z50-log/PCM33.OFF\0' and b==0
   ret=0 if DMA==5 else -2
  elif op==168:
   assert dmastate==['start'] and b==1 and c==250
   ret=0 if case=='starved' else 1
  elif op==3:
   assert a==0 and c==1026
   reads.append(a)
   if case=='badfile':ret=0
   elif case=='trunc':ret=1026
   elif case=='odd':ret=5
   elif len(reads)==2:ret=0 if case=='earlyclose' else -11
   elif case=='starved' and len(reads)>2:ret=-11
   elif len(reads)>20:ret=0
   else:
    m.mem_write(b,struct.pack('<512h',*(i*128-32768 for i in range(512))))
    ret=1024
  elif op==5 and bytes(m.mem_read(a,12))==b'/dev/z50pcm\x00':
   assert b==0x80001 and not dmastate
   dmastate.append('open');ret=5 if DMA else 0xfffffffe
  elif op==5:
   assert m.mem_read(a,9)==b'/dev/mem\x00'
   ret=4
  elif op==54:
   assert a==5 and DMA
   if b==0x7a50:
    assert dmastate==['open'] and state[0x231]&32
    if case.startswith('delayed'):assert state[0x31]==16 and state.get(0x28,0)==0
    else:assert state[0x31]==0xc4 and state[0x28]==0x6f
    if DMA==2:ret=-5
    else:dmastate[:]=['start'];ret=0
   elif b==0x80247a52:
    assert dmastate==['start'];hw=max(0,len(dma)-1024)
    if case.startswith('delayed') and not dma:
     n=2 if case=='delayed_stall' else 2+max(0,len(ticks)-5)*(8 if case=='delayed_fast' else 4)
     hw=n*256
    for i,v in enumerate((hw,len(dma),hw//256,hw//256,0,0,int(case=='delayed_fault'),0,1)):w(c+4*i,v)
    ret=0
   elif b==0x7a51:
    assert dmastate==['start'];dmastate[:]=['stop'];ret=0
   else:raise ValueError(b)
  elif op==6:
   assert a==5 and dmastate in (['open'],['stop']);dmastate.append('closed');ret=0
  elif op==4 and a==5:
   assert dmastate==['start'] and c%4==0 and 0<c<=2560
   assert state[0x31]==0xc4 and state[0x28]==0x6f and state[0x1a]==0x190 and state[0x231]&32
   assert state[0x69]==0xb0 and state[0x63]==2 and state[0x6b]==0x3f and state[0x6d]==0xc3
   if DMA==4:
    m.reg_write(UC_ARM_REG_R0,0xfffffffb);return
   if DMA==3:c=min(c,404)
   for v in struct.unpack('<%dI'%(c//4),m.mem_read(b,c)):
    assert v>>16==v&65535 and abs(((v&65535)^32768)-32768)<=7700
    dma.append(v)
   ret=c
  elif op==192:
   assert a==0 and b==4096 and c==3 and m.reg_read(UC_ARM_REG_R4)==4
   ret={0x4281:clk,0x2c080:audio,0x4282:g,0x2c0a0:s-0x600}[m.reg_read(UC_ARM_REG_R5)]
  elif op==263:
   ms=len(ticks)*(4 if case=="badrate" else (97 if case.startswith("delayed") else 64)) if not music else ticks[-1]+(5 if case=="slow" and len(ticks)%5==0 else 4)
   if case.startswith("delayed") and len(ticks)>=5:ms=ticks[-1]+64
   w(b,100+ms//1000);w(b+4,(ms%1000)*1000000);ticks.append(ms)
   ret=int(case=='timer' and len(ticks)>20)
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
  if a==clk+40:assert v in [0x310041d0,0x31004190,0x31004110]
  elif a in (clk+0x138,clk+0x238):
   assert v in (0x100000,0x200000)
   if case!='gate_fail':w(clk+56,r(clk+56)|v if a==clk+0x138 else r(clk+56)&~v)
  elif audio<=a<audio+4096:
   assert r(clk+56)==0
   assert r(clk+40)==0x31004110 and a-audio in (0x104,0x108,0x10c,0x110,0x114,0x214)
   if a-audio==0x214:assert case!='if1busy' and v in [0x3030000,0x43030000,0x10d0000]
   if a-audio==0x104 and v:
    assert r(audio+0x214)==0x43030000
    assert state[0x31]==0xc4 and state[0x28]==0x6f and state[0x1a]==0x190 and state[0x231]&32
    assert v>>16==v&65535 and abs(((v&65535)^32768)-32768)<=7700
    assert state[0x69]==0xb0 and state[0x63]==2 and state[0x6b]==0x3f and state[0x6d]==0xc3
    music.append(v)
   if a-audio==0x110:assert not v&0x20000000
  elif a==g+20:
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
     if k==0x800f and (sent or case=="cold") and (case=='lost' or state[0x202]!=2 or state[0x7c]!=9):rx=0
     if case=='fault' and k==0x809c and sent and sent[-1]==(0x9c,0x18):rx=0
     if case=='thermal' and k==0x802f and (music or dma):rx=1
    else:
     if k==15:
      assert v==0x6243 and (not sent or case=='cold') and not state.get(0x1a,0)
      state.update({8:0x1e4,0x202:0,0x5e:0})
     if k==127:
      assert sent[-1:]==[(15,0x6243)] and v==0
      state.update({0x81:0,0x7c:0})
     assert k in (15,127,0x81,0x202,0x5e,0x7c,7,0x19,0x1c,0x9b,0x9c,0xa0,0xa1,0x231,0x248,8,0x38,0x1a,0x28,0x31,0x33,0x63,0x69,0x6b,0x6d)
     sent.append((k,v))
     if k==0x31:
      state[5]=(state[5]&~8)|((v&16)>>1)
      if v==0xc4:assert state[0x231]&32 and state[0x30]&2
     if k==0x28:v&=255
     if k==0x231:
      assert v==32 and not initial[k]&32
      state[k]&=~v
     else:state[k]=v|(0x4000 if k==0x38 else 0)
     if k==0x9b and v==9:
      assert r(audio+0x114)==0xc3030000 and state[0x9c]==24
      if case!='nolock' and state[0x248]==0x1f and (case!='second' or sent.count((0x9b,9))==2):state[0x231]|=32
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
 m.emu_start(entry,0,count=55000000)
 assert result==[expect],(case,result,lines)
 assert all(state[k]==initial.get(k,0) for k in state), (case,[(k,state[k],initial.get(k,0)) for k in state if state[k]!=initial.get(k,0)])
 if case not in ('pins','busy','unknown'):
  assert all(r(s+k)==v for k,v in reset.items()) and not r(s+60)
  assert r(g+20)==0x401

 assert not r(clk+56)
 assert all(r(audio+o)==v for o,v in if0.items())
 assert r(clk+40)==(0 if case=='clock' else 0x310041d0)
 if case.startswith("delayed") and expect:assert not music and not dma and (0x31,0xd3) not in sent
 if DMA==2:assert dmastate==['open','closed']
 elif DMA and dmastate:assert dmastate==['stop','closed'],dmastate
 if DMA in (1,3) and music:raise AssertionError('PIO music on the DMA path')
 if DMA in (2,4,5):assert len(music)>100 and not dma
 if DMA==5:assert not dmastate
 if DMA==4:assert lines[-1]=='mode=DMA-to-PIO'
 music=music or dma
 if case=="slow":
  assert int(lines[11].split()[1],16)==19*512 and 9200<len(music)<(10300 if DMA else 9690),(len(music),lines[11])
 if not expect and case not in ("earlyclose","starved"):
  assert (0x9b,9) in sent and len(set(music))>100
  assert int(lines[11].split()[1],16)==19*512,lines[:13]
 if case=='nolock':assert not music and all(k!=0x31 for k,v in sent)
 print('SIMULATED','DMA' if DMA else 'PIO',case,lines[:1],len(music),'words',lines[10] if DMA and dma else '')
if __name__=='__main__':
 DMA=int(sys.argv[2])
 if DMA>1:
  run(Path(sys.argv[1]),'present',0)
  print('EXTRA-PASS',DMA)
  sys.exit(0)
 for case,expected in [('badfile',10),('odd',10),('trunc',10),('badrate',11),('delayed',0 if DMA else 11),('delayed_stall',11),('delayed_fast',11),('delayed_fault',11),('earlyclose',0),('starved',0),('cold',0),('gate_fail',9),('clock',9),('if1busy',2),('pins',5),('busy',5),('unknown',5),('timeout',7),('absent',7),('already',5),('hot',5),('no_sensor',5),('fault',4),('lost',7),('stale',5),('nolock',4),('thermal',2),('timer',3),('present',0),('slow',0)]:
  run(Path(sys.argv[1]),case,expected)
 print('SUITE-PASS',DMA)

