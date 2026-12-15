"""Read a bounded extension of the Z50 S70R codec data, using FEE2 only."""
from z50_audio_board30 import WpdCamera,DebugClient,d
import hashlib,struct
prefix=(d.parent/'live27/codec-460f197ccc57.bin').read_bytes()
if hashlib.sha256(prefix).hexdigest()!='460f197ccc57f685cdd731082ecd4a7bdc2202094b3bfcb82caf209e906ec56d':raise ValueError('prefix hash')
with WpdCamera(require_vid='vid_04b0&pid_0444') as cam:
 c=DebugClient(cam)
 c.ram_via_words=True
 probe=c.probe()
 if probe['build']!='S70R':raise ValueError('unexpected build')
 c.allow_playback_mode()
 word=lambda a:int.from_bytes(c.words(a)[:4],'little')
 a=word(0xc1808abc)
 def check():
  if (word(0xc1808abc),word(0xc1808b94))!=(0xc994f040,0xc9954acb) or a!=0xc994f040:raise ValueError('pointers')
  for i in [0,12,332,12766,len(prefix)-32]:
   if c.ram(a+i,32)!=prefix[i:i+32]:raise ValueError('prefix mismatch')
 check()
 end=0
 for off in (0x7f45,0x8125,0x84e5,0x98e5):
  h=c.ram(a+off,5)
  n=struct.unpack_from('<H',h,3)[0]
  print(hex(off),h.hex(),n,flush=True)
  if h[0]!=0xf0 or not 0<n<=512:raise ValueError('unknown subtable')
  end=max(end,off+5*(1+n))
 if end>0xa000:raise ValueError('extent')
 data=prefix+c.ram(a+len(prefix),end-len(prefix))
 check()
 if c.ram(a+end-32,32)!=data[-32:]:raise ValueError('tail mismatch')
 digest=hashlib.sha256(data).hexdigest()
 out=d/'codec30.bin'
 if out.exists() and out.read_bytes()!=data:raise ValueError('different snapshot already exists')
 out.write_bytes(data)
 out.with_suffix('.sha256').write_text(digest+'\n')
 print('verified through',hex(end),digest)
