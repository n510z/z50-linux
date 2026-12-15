"""Read Z50 C2.60 runtime control words only, no audio buffers or MMIO."""
from z50_audio_board30 import WpdCamera,DebugClient,get,d,time,json
with WpdCamera(require_vid='vid_04b0&pid_0444') as cam:
 c=DebugClient(cam)
 print(c.probe(),c.property(0xd1a6),flush=True)
 c.allow_playback_mode()
 if get(c,0xc1808aa4,8)!=[6,0xc18046ec]:raise ValueError('unexpected channel')
 with (d/('play-%s.jsonl'%time.strftime('%H%M%S'))).open('x') as f:
  stop=__import__('pathlib').Path(f.name).with_suffix('.stop')
  print('Stop file',stop,flush=True)
  t0=time.monotonic()
  state=None
  while time.monotonic()-t0<140:
   s={'sec':round(time.monotonic()-t0,3)}
   for k,a,n in [('driver',0xc1808b3c,0x20),('runtime',0xc1d49678,0x34),('codec',0xc1808ab8,0x18),('audio',0xc18059f8,0x84),('ring',0xc1d497dc,0x20),('sio',0xc18020e8,0x60)]:
    s[k]=get(c,a,n)
   s['mode']=s['driver'][5]>>8&255
   s['vol']=s['driver'][0]>>8&255
   f.write(json.dumps(s)+'\n');f.flush()
   now=s['mode'],s['vol'],s['runtime'][:12]
   if now!=state:
    print(s['sec'],*now,flush=True)
    state=now
   if stop.exists():break
   time.sleep(.14)
