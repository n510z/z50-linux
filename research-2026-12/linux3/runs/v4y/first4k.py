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
 a=mmap.mmap(3,0xbdf000,flags=1,prot=1,offset=off&~4095)
 k=off&4095
 def rows(j,n,step):
  return b''.join(a[k+j+3840*y:k+j+3840*y+3840:32] for y in range(0,n,step))
 raw.append(rows(0,2160,32)+rows(3840*2160,1080,16)+rows(3840*2160+1,1080,16))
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
  ps.append(np.frombuffer(a,dtype='u1').reshape(-1,a.line_size)[:a.height:32>>bool(i),:a.width:32>>bool(i)])
 return np.stack(ps)
def compare(name,path,begin,end):
 hw=np.fromfile(p/(name+'.buf'),dtype='u1').reshape(13,3,68,120).astype(np.int16)
 with av.open(path) as c:
  ref=np.array([pixels(f) for i,f in zip(range(end),c.decode(video=0)) if i>=begin]).astype(np.int16)
 out=[]
 for i,h in enumerate(hw):
  delta=abs(h-ref)
  idx=delta.mean((1,2,3)).argmin()
  d=delta[idx]
  print('bank',i,'best',begin+idx,'MAE YUV',np.round(d.mean((1,2)),2),'err>16',round((d>16).mean()*100,2))
  out.append(np.hstack((h.transpose(1,2,0),ref[idx].transpose(1,2,0))))
 Image.fromarray(np.vstack(out).astype('u1'),'YCbCr').convert('RGB').save(p/(name+'.png'))
import io
f='/run/z50-log/DCIM/100NZ_50/DSC_0002.MOV'
name='uhd'

part=p/'uhd-first-end.bin'
if not part.exists():
 with Board() as b:
  assert int(b.cmd('sh stat -c %s '+f))==270419255
  import readcam
  c=22080
  d=bytearray()
  for i in range(3200000//c,(4040189+c-1)//c):
   for n in range(4):
    try:z=base64.b64decode(b.cmd(f"sh dd if={f} bs={c} skip={i} count=1 2>/dev/null|base64"))
    except ValueError:continue
    if len(z)==c:break
   else:raise ValueError(i)
   d.extend(z)
  part.write_bytes(d[3200000%c:])
src=io.BytesIO()
src.write((p/'uhd-head.bin').read_bytes())
src.write(part.read_bytes())
src.seek(270419255-200000)
src.write((p/'uhd-tail.bin').read_bytes())
src.seek(0)
with av.open(src) as c:
 packet=next(c.demux(video=0))
 assert packet.pos==2752528 and packet.size==1287661 and packet.is_keyframe
 frames=packet.decode()+c.streams.video[0].codec_context.decode(None)
 assert len(frames)==1
 ref=pixels(frames[0]).astype(np.int16)
 hw=np.fromfile(p/'uhd.buf',dtype='u1').reshape(13,3,68,120)[0].astype(np.int16)
 err=abs(hw-ref)
 print('DSC_0002 IDR MAE YUV',err.mean((1,2)),'max',err.max(),'>16',np.mean(err>16))
