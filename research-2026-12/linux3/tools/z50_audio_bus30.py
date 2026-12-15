"""Isolated stock Z50 SPI read and polled transfer, using deliberately synthetic replies."""
from z50_audio_trace30 import uc,call,pack,d,play,struct,json,UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ,UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_PC,UC_ARM_REG_LR
S=0x2c0a0600
def run(reply):
 u=uc()
 u.mem_map(S&~4095,4096)
 word=lambda addr: int.from_bytes(u.mem_read(addr,4),'little')
 u.mem_write(S+0x48,pack([play[0]['sio'][8]]))
 u.mem_write(S+0x14,pack([0x2c]))
 call(u,0x1006916a,0xc18020e8,0xc180aad4+0x34)
 cs=[];frames=[];events=[]
 def hook(m,pc,n,ctx):
  a,b,c,e=[m.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
  if pc==0x101af0d4:
   if a!=word(0xc1808ab4):raise ValueError('chip select')
   cs.append(b);events.append(['cs',b])
  elif pc==0x10117c24:
   if (c,e)!=(1,1) or cs!=[0]:raise ValueError('unexpected read')
   frames.append(word(a)&0xffff)
   events.append(['tx',frames[-1]])
   m.mem_write(b,struct.pack('<H',reply if len(frames)==2 else 0))
  elif pc==0x101186cc:events.append(['wait',a])
  elif pc==0x100dbd16:pass
  else:return
  m.reg_write(UC_ARM_REG_R0,0)
  m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
 # Intercept functions outside the mapped sub-image at their entry, never execute them.
 u.mem_map(0x101af000,4096)
 u.hook_add(UC_HOOK_CODE,hook)
 if call(u,0x10117cb8,15,0x20001000) or word(0x20001000)!=reply:raise ValueError('command')
 if cs!=[0,1] or frames!=[0x800f,0]:raise ValueError(events)
 tx=[]
 def wr(m,kind,a,n,v,ctx):
  events.append(['spi_write',a-S,v])
  if a==S:
   tx.append(v)
   m.mem_write(S+4,pack([reply if len(tx)==2 else 0]))
   m.mem_write(S+0x14,pack([0x0c]))
 def rd(m,kind,a,n,v,ctx):
  events.append(['rx',word(a)])
  m.mem_write(S+0x14,pack([0x2c]))
 u.hook_add(UC_HOOK_MEM_WRITE,wr,begin=S,end=S+0xff)
 u.hook_add(UC_HOOK_MEM_READ,rd,begin=S+4,end=S+7)
 for val in frames:
  u.mem_write(0x20001010,pack([val]))
  u.mem_write(0x20001020,pack([0x20001010,0x20001018,1,1,0,0]))
  if call(u,0x100694a4,0xc18020e8,0x20001020):raise ValueError('polled mode')
 if tx!=frames or word(0x20001018)!=reply or word(S+0x3c)!=0:raise ValueError(events)
 return events
if __name__=='__main__':
 tests={hex(v):run(v) for v in [0,0xffff,0x1234,0x6243]}
 (d/'synthetic-bus30.json').write_text(json.dumps(tests,indent=1))
 print('synthetic only',list(tests),tests['0x1234'])
