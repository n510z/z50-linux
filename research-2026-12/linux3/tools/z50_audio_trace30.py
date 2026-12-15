"""Z50 C2.60. Isolate table interpreter and SIO6 setup in Unicorn, no hardware access."""
from pathlib import Path
import struct,hashlib,json
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ,UC_PROT_READ,UC_PROT_EXEC
from unicorn.arm_const import *
root=Path(__file__).resolve().parents[2]
d=root/'linux3/runs/audio30'
rom=(root/'emulator/firmware/extracted/z50-eg-stock.bin').read_bytes()
tbl=(d.parent/'live27/codec-460f197ccc57.bin').read_bytes()
assert hashlib.sha256(rom).hexdigest()=='57e834fac8f921c18c99abe0b1469edbaca71cb1957794bb9f138bd223d30fc1'
assert hashlib.sha256(tbl).hexdigest()=='460f197ccc57f685cdd731082ecd4a7bdc2202094b3bfcb82caf209e906ec56d'
ext=d/'codec30.bin'
if ext.exists():
 data=ext.read_bytes()
 if not data.startswith(tbl) or len(data)>0xa000 or hashlib.sha256(data).hexdigest()!=ext.with_suffix('.sha256').read_text().strip():raise ValueError('bad extension')
 tbl=data
bo=json.loads(next(d.glob('board-*.json')).read_text())
samples=[json.loads(l) for l in next(d.glob('play-*.jsonl')).read_text().splitlines()]
play=[x for x in samples if x['mode']==3]
def pack(l):return struct.pack('<%dI'%len(l),*l)
def uc():
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
 for a,n in [(0x10069000,0x2000),(0x10117000,0x2000),(0x1018e000,0x3000),(0x10632000,4096),(0x100db000,4096),(0x10172000,4096),(0x100d7000,8192)]:
  u.mem_map(a,n,UC_PROT_READ|UC_PROT_EXEC)
  u.mem_write(a,rom[a-0x10020000:a-0x10020000+n])
 for a,n in [(0x20000000,0x10000),(0xc1808000,0x4000),(0xc1d49000,4096),(0xc1802000,4096),(0xc1805000,4096)]:u.mem_map(a,n)
 u.mem_map(0xc994f000,0xb000,UC_PROT_READ)
 u.mem_write(0xc994f040,tbl)
 u.mem_write(0xc1808aa4,pack(bo['codec']))
 u.mem_write(0xc180aad4,pack(bo['sio']))
 u.mem_write(0xc18020e8,pack(play[0]['sio']))
 return u
def call(u,pc,a,b):
 for r,v in [(UC_ARM_REG_SP,0x2000f000),(UC_ARM_REG_LR,0x20000001),(UC_ARM_REG_R0,a),(UC_ARM_REG_R1,b)]:u.reg_write(r,v)
 try:u.emu_start(pc|1,0x20000000,count=100000)
 except Exception as e:raise ValueError(('at',hex(u.reg_read(UC_ARM_REG_PC)),str(e))) from e
 assert u.reg_read(UC_ARM_REG_PC)==0x20000000
 return u.reg_read(UC_ARM_REG_R0)
def spi():
 u=uc();u.mem_map(0x2c0a0000,4096)
 u.mem_write(0x2c0a0648,pack([play[0]["sio"][8]]))
 trace=[]
 def wr(u,k,a,n,v,x):
  if 0x2c0a0600<=a<0x2c0a0700:trace.append([hex(a),hex(v)])
 u.hook_add(UC_HOOK_MEM_WRITE,wr)
 call(u,0x1006916a,0xc18020e8,0xc180aad4+0x34)
 print('SIO6 setup simulated, FIFO depth',play[0]['sio'][8],trace)
 return trace
def table(idx,sample,shadow=None):
 u=uc()
 u.mem_write(0xc1d49678,pack(sample['runtime']))
 events=[]; missing=[]; unknown=[]
 if shadow is None:shadow={}
 def ctrl(u,pc,n,_):
  a,b=u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)
  if pc==0x10117c56:
   shadow[a]=b & 65535
   events.append(['write',a,b])
  elif pc==0x10117cb8:
   events.append(['read',a])
   if a not in shadow:unknown.append(a)
   u.mem_write(b,struct.pack('<H',shadow.get(a,0)))
  elif pc==0x10172d3e:events.append(['delay',a])
  elif pc==0x100dbd16:pass
  else:return
  u.reg_write(UC_ARM_REG_R0,0)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 def watch(u,k,addr,n,v,x):
  if addr<0xc994f040 or addr+n>0xc994f040+len(tbl):missing.append(addr-0xc994f040);u.emu_stop()
 u.hook_add(UC_HOOK_MEM_READ,watch,begin=0xc994f000,end=0xc9959fff)
 u.hook_add(UC_HOOK_CODE,ctrl)
 group=0 if idx<2 else 1+(idx-2)//7
 item=idx if group==0 else (idx-51 if group==8 else (idx-2)%7+(9 if group in [2,5] else 2))
 expected=struct.unpack_from('<I',rom,0x10632dd0-0x10020000+4*idx)[0]
 if call(u,0x1018e87c,item,group)!=expected:raise ValueError('bad offset mapping')
 try:ret=call(u,0x10117f4e,item,group)
 except (AssertionError,ValueError):
  if not missing:raise
  return dict(index=idx,call=[item,group],missing=hex(missing[0]),status=None,events=events,reads_without_prior_write=unknown)
 return dict(index=idx,call=[item,group],status=ret,events=events,reads_without_prior_write=unknown)
if __name__=='__main__':
 trace=spi()
 results=[]
 for i in range(57 if ext.exists() else 51):
  try:
   t=table(i,play[0]);results.append(t)
   if 'missing' in t:print('INCOMPLETE',i,t['missing'])
   elif t['events']:print(i,t['status'],len(t['events']),' '.join(':'.join([o[0]]+['%04x'%n for n in o[1:]]) for o in t['events'] if o[0]!='write' or o[1] in (0x19,0x1a,0x28,0x29,0x31,0x6e,0xa,0xb)))
  except Exception as e:raise RuntimeError(i) from e
 gains={}
 for s in play:
  if s['runtime'][7]!=s['runtime'][8] or s['runtime'][7]+1!=s['vol']:continue
  idx=s['runtime'][7]
  if str(idx) not in gains:gains[str(idx)]=table(21,s)
 # Exercise every level with the same snapshot, changing only the two selectors.
 # This is a model of the observed part of table 21. No command is sent.
 model=[]
 for level in range(1,31):
  sample=dict(play[0]);vals=list(sample['runtime'])
  vals[7:9]=[level-1]*2;sample['runtime']=vals
  part=table(21,sample)
  if part.get('missing') not in (None,'0x8129'):raise ValueError('early failure')
  regs={e[1]:e[2] for e in part['events'] if e[0]=='write'}
  v=0x36+4*(level-1)
  if [regs[k] for k in (10,11,40,41)]!=[v,256+v,121,377]:raise ValueError(('unexpected gain',level,regs))
  obs=gains.get(str(level-1))
  if obs and obs['events']!=part['events']:raise ValueError(('runtime mismatch',level))
  model.append([level,hex(v),hex(v+256),hex(121),hex(377),int(obs is not None)])
 import csv
 with (d/'gain30.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['model_level','reg_0a','reg_0b','reg_28','reg_29','matched_sample']);w.writerows(model)
 print('model levels',len(model),'matching samples by level',sum(row[-1] for row in model))
 (d/'offline.json').write_text(json.dumps(dict(spi=trace,tables=results,gains=gains),indent=1))
 print('complete',sum(t['status']==0 for t in results),'gain indices',[k for k,t in gains.items() if t['status']==0])
