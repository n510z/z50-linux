from readcam import *
from checkquant import sc,pack
import av,io
def split(data):
 while data:
  n=int.from_bytes(data[:4],'big')
  assert n>0 and n+4<=len(data)
  yield data[4:n+4]
  data=data[4+n:]
def variant(cfg):
 n=int.from_bytes(cfg[6:8],'big')
 s=cfg[8:8+n]
 q=cfg[11+n:11+n+int.from_bytes(cfg[9+n:11+n],'big')]
 assert s[4]==172
 bits=''.join(f'{i:08b}' for i in q).rstrip('0')
 assert bits.endswith('10000000011'),bits
 return s[:4]+b'\xad\0'+s[5:],pack(bits[:-11]+'011')
def frames(d):
 with av.open(io.BytesIO(d),format='h264') as c:return [hashlib.sha256(f.to_ndarray().tobytes()).digest() for f in c.decode(video=0)]
if __name__=='__main__':
 path=p/'SINTEL-A1080.MP4'
 with av.open(str(path)) as c:
  v=c.streams.video[0]
  s,q=variant(v.codec_context.extradata)
  print(s.hex(),q.hex())
  stream=sc+s+sc+q
  for i,pkt in enumerate(c.demux(video=0)):
   if i>=12:break
   for unit in split(bytes(pkt)):
    if unit[0]&31!=6:stream+=sc+unit
 with av.open(str(path)) as c:
  fs=[hashlib.sha256(f.to_ndarray().tobytes()).digest() for i,f in zip(range(12),c.decode(video=0))]
 assert frames(stream)==fs
 print('verified 12')
 (p/'test.264').write_bytes(stream)
 with Board() as b:
  assert not b.cmd('sh pidof movie || true')
  b.send(p/'test.264','/run/motion.264')
  print(b.cmd("sh /etc/z50-desktop/movie -w 1920 -h 1088 -frames 12 -file /run/motion.264 2>&1; grep h264 /proc/interrupts"))
