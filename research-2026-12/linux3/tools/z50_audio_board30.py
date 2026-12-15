"""Read stock Z50 audio GPIO descriptors and cached SIO setup from RAM only."""
import sys,struct,json,time
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'emulator/tools/z50_usb'))
from z50_debug import DebugClient
from z50_ptp import WpdCamera
d=root/'linux3/runs/audio30'
def get(c,addr,n):
 if not 0xc1800000<=addr<=0xc2000000-n or addr&3:raise ValueError(hex(addr))
 data=b''.join(c.words(addr+i) for i in range(0,n,16))[:n]
 return list(struct.unpack('<%dI'%(n//4),data))
def run():
 with WpdCamera(require_vid='vid_04b0&pid_0444') as cam:
  c=DebugClient(cam)
  s=dict(probe=c.probe(),mode=c.property(0xd1a6))
  print(s,flush=True)
  if s['probe']['build']!='S70R':raise ValueError('unexpected firmware')
  c.allow_playback_mode()
  s['codec']=get(c,0xc1808aa4,0x2c)
  if s['codec'][0]&255!=6 or s['codec'][1:4]!=[0xc18046ec,0xc1804724,0xc18046b4]:raise ValueError('unexpected board')
  for i,v in enumerate(s['codec'][1:5]):
   if not 0xc1802000<=v<0xc1808000:raise ValueError('unknown pin descriptor')
   s['pin%d'%i]=get(c,v,0x38)
  s['sio']=get(c,0xc180a864+6*0x68,0x68)
  s['audio']=get(c,0xc18059f8,0x64)
  s['audioDriver']=get(c,0xc1808b10,0x90)
  s['runtime']=get(c,0xc1d49678,0x34)
  if get(c,0xc1808aa4,20)!=s['codec'][:5]:raise ValueError('changed during capture')
  for k in list(s)[2:]:print(k,' '.join('%08x'%v for v in s[k]))
  d.mkdir(exist_ok=True)
  out=d/('board-%s.json'%time.strftime('%H%M%S'))
  out.write_text(json.dumps(s,indent=2))
  print(out)
if __name__=='__main__':run()
