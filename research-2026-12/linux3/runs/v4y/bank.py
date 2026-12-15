from pathlib import Path
import sys
sys.path.insert(0,'runs/v4x')
from readcam import Board,pull,base64,zlib,hashlib
import av,numpy as np
from PIL import Image
p=Path('runs/v4y')
def sample(b,name):
 code="""import mmap,zlib
raw=[]
for i in range(13):
 off=0xb1000000+i*0xbdd800 if i<8 else 0xb9000000+(i-8)*0xbdd800
 a=mmap.mmap(3,0x302000,flags=1,prot=1,offset=off&~4095)
 k=off&4095
 def rows(j,n,step):
  return b''.join(a[k+j+1920*y:k+j+1920*y+1920:16] for y in range(0,n,step))
 raw.append(rows(0,1080,16)+rows(1920*1088,540,8)+rows(1920*1088+1,540,8))
 a.close()
open('/tmp/bank-y.z','wb').write(zlib.compress(b''.join(raw),1))
print('frame-ready')"""
 print(b.check("sh chroot /run/z50-x/root /usr/bin/python3 -I -S -c \"exec(__import__('base64').b64decode('"+base64.b64encode(code.encode()).decode()+"'))\" 3</dev/mem","frame-ready"))
 f='/run/z50-x/root/tmp/bank-y.z'
 raw=zlib.decompress(pull(b,f,int(b.cmd('sh stat -c %s '+f))))
 assert len(raw)==13*120*68*3
 (p/(name+'.buf')).write_bytes(raw)
def pixels(f):
 ps=[]
 for i,a in enumerate(f.planes):
  ps.append(np.frombuffer(a,dtype='u1').reshape(-1,a.line_size)[:a.height:16>>bool(i),:a.width:16>>bool(i)])
 return np.stack(ps)
def compare(name,path,begin,end):
 hw=np.fromfile(p/(name+'.buf'),dtype='u1').reshape(13,3,68,120).astype(np.int16)
 with av.open(str(path)) as c:
  ref=np.array([pixels(f) for i,f in zip(range(end),c.decode(video=0)) if i>=begin]).astype(np.int16)
 out=[]
 for i,h in enumerate(hw):
  delta=abs(h-ref)
  idx=delta.mean((1,2,3)).argmin()
  d=delta[idx]
  print('bank',i,'best',begin+idx,'MAE YUV',np.round(d.mean((1,2)),2),'err>16',round((d>16).mean()*100,2))
  out.append(np.hstack((h.transpose(1,2,0),ref[idx].transpose(1,2,0))))
 Image.fromarray(np.vstack(out).astype('u1'),'YCbCr').convert('RGB').save(p/(name+'.png'))
if __name__=='__main__':
 name='motion'
 if not (p/(name+'.buf')).is_file():
  with Board() as b:
   assert not b.cmd('sh pidof movie || true')
   print(b.cmd('sh cat /run/touch-y.log; grep h264 /proc/interrupts'))
   t=b.cmd('sh /etc/z50-desktop/movie -movie -seek 12050 -frames 336 -file /run/z50-log/DCIM/SINTEL1080.MP4 2>&1; grep h264 /proc/interrupts')
   print(t,flush=True)
   assert 'outputs=48' in t
   sample(b,name)
 compare(name,'runs/v4x/SINTEL-A1080.MP4',288,336)
