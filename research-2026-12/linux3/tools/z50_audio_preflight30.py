"""Read-only checks on Z50 Linux. No codec transactions, no FIFO reads."""
from pathlib import Path
import re,time,json
d=Path(__file__).resolve().parents[1]/'runs/audio30'
S=0x2c0a0600
# Only known GPIO and SIO pages. No access to the audio data engine.
spans=[(0x04282000+r+p,1) for r in (0,256,512,768,1024) for p in (20,40)]
spans += [(S+8,6),(S+32,1),(S+52,3),(S+72,2),(S+96,1)]
def check(reg):
 reasons=[]
 for a,mask,want,name in [(0x04282014,1,1,'CS level'),(0x04282114,1,1,'CS direction'),
    (0x04282128,0x1c0,0x140,'clock and data directions'),(0x04282228,0x140,0x140,'clock and data mux'),
    (S+0x14,0x134,0x24,'idle'),(S+0x20,0xffffffff,0,'interrupts'),(S+0x3c,0xffffffff,0,'enable'),
    (S+0x48,511,16,'depth'),(S+0x60,0xffffffff,0,'reset')]:
  if reg.get(a,-1)==-1 or reg[a]&mask!=want:reasons.append(name)
 state=[reg.get(S+o) for o in (8,12,16,24,28,52,56,76)]
 if state not in [[0,33,0x1f00,0,0,0x800000,0,8],[9,39,0xf00,0,0,0x1fe0,0,0x808]]:reasons.append('unknown config')
 return reasons
def capture(board):
 regs={}
 for a,n in spans:
  out=board.cmd('peek 0x%08x %d'%(a,n))
  for line in out.splitlines():
   m=re.fullmatch(r'([0-9a-fA-F]{8}):((?: [0-9a-fA-F]{8})+)',line.strip())
   if not m:raise ValueError(out)
   for i,v in enumerate(m[2].split()):regs[int(m[1],16)+4*i]=int(v,16)
  if any(a+i*4 not in regs for i in range(n)):raise ValueError(out)
 return regs
if __name__=='__main__':
 from v4_usb import Board
 with Board() as b:
  print(b.cmd('sh uname -a'))
  first=capture(b)
  last=capture(b)
 out=[dict(registers={hex(k):hex(v) for k,v in r.items()},blockers=check(r)) for r in (first,last)]
 d.mkdir(exist_ok=True)
 (d/time.strftime('pins-%Y%m%d-%H%M%S.json')).write_text(json.dumps(out,indent=1))
 print(out[-1])
 if any(x['blockers'] for x in out):raise SystemExit(2)
