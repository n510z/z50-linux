from readcam import *
import time
code="""import hashlib,struct,zlib
a=open('/run/user/1000/Xvfb_screen0','rb').read()
w=struct.unpack_from('>20I',a)
assert w[4:6]==(720,480) and w[11:13]==(32,2880)
a=a[w[0]+w[19]*12:]
print(hashlib.sha256(a[2880*90:2880*330]).hexdigest(),hashlib.sha256(a[2880*40:2880*80]).hexdigest())
raw=b''.join(a[j*2880+k:(j+1)*2880:12] for j in range(0,480,3) for k in (2,1,0))
open('/tmp/ov-TAG.z','wb').write(zlib.compress(raw,1))"""
with Board() as b:
 assert not b.cmd('sh pidof movie || pidof media || true')
 b.send(Path('runs/v4/media'),'/run/z50-x/root/tmp/media-x')
 b.check('sh chmod 755 /run/z50-x/root/tmp/media-x && echo TEST','TEST')
 print(b.cmd("user Z50_PREVIEW=1 setsid /tmp/media-x /media/Card/DCIM/SINTEL1080.MP4 </dev/null >/tmp/ov-ui.log 2>&1 &"))
 def act(op):
  b.check('user test "$(xdotool getwindowfocus getwindowname)" = "Z50 Video" && xdotool '+op+' && echo DONE','DONE')
 for i in range(10):
  time.sleep(.65)
  if 'preview-frame' in b.cmd('user tail -4 /tmp/ov-ui.log'):break
 else:raise ValueError(b.cmd('user tail -4 /tmp/ov-ui.log'))
 act('key space')
 logs=[]
 for name in ('on','off'):
  if name=='off':act('mousemove 370 220 click 1')
  time.sleep(.6)
  s=b.cmd('user python3 -I -S -c "exec(__import__(\'base64\').b64decode(\''+base64.b64encode(code.replace('TAG',name).encode()).decode()+'\'))"')
  print(name,s,flush=True)
  logs.append(s.split())
 act('key q')
 import numpy as np
 from PIL import Image
 ims=[]
 for name in ('on','off'):
  f='/run/z50-x/root/tmp/ov-'+name+'.z'
  raw=zlib.decompress(pull(b,f,int(b.cmd("sh stat -c %s "+f))))
  ims.append(np.frombuffer(raw,dtype='u1').reshape(160,3,240).transpose(0,2,1))
 Image.fromarray(np.hstack(ims)).save(p/'panels.png')
 assert logs[0][0]==logs[1][0] and logs[0][1]!=logs[1][1]
 print('LIVE-PREVIEW-PANELS-PASS')
