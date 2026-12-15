from checkquant import *
import struct
def rgb(f):
 w,h=720,404
 y,u,v=[np.frombuffer(m,dtype='u1').reshape(-1,m.line_size).astype(np.int32) for m in f.planes]
 fw=min(w,h*f.width//f.height)
 i=np.arange(fw)*(65536*f.width//fw)>>16
 j=(np.arange(h)*f.height//h)[:,None]
 a,b,c=y[j,i],u[j//2,i//2]-128,v[j//2,i//2]-128
 out=np.zeros((h,w,4),np.uint8)
 out[:,(w-fw)//2:(w-fw)//2+fw,:3]=np.stack([a+(454*b>>8),a-((88*b+183*c)>>8),a+(359*c>>8)],2).clip(0,255)
 return out.tobytes()
raw=bytearray(int((p/'hd-length.txt').read_text()))
raw[:1600000]=source[:1600000]
raw[-260000:]=(p/'hd-end.bin').read_bytes()
with av.open(io.BytesIO(raw)) as c:
 s=c.streams.video[0]
 total=s.frames
 print(s,s.duration,s.frames,s.average_rate)
 data=sc+sps+sc+pps
 for i,q in enumerate(c.demux(s)):
  if i==4:break
  b=bytes(q)
  while len(b)>0:
   n=int.from_bytes(b[:4],'big')
   data+=sc+b[4:n+4];b=b[4+n:]
with av.open(io.BytesIO(data),format='h264') as c:
 frames=list(c.decode(video=0))
 print(len(frames),[f.pict_type for f in frames])
 digest=hashlib.sha256()
 for i,f in enumerate(frames):
  duration=1001*1000000//60
  digest.update(struct.pack('<II',i*duration//1000000,total*duration//1000000)+rgb(f))
 print('ref',digest.hexdigest())
 # ARM libavcodec 59 drops the two leading B pictures before the first I.
 assert [int(f.pict_type) for f in frames]==[3,3,1,2]
 h=hashlib.sha256()
 for i,f in enumerate(frames[2:]):
  h.update(struct.pack('<II',i*duration//1000000,total*duration//1000000)+rgb(f))
 print('ref I,P',h.hexdigest())
 assert h.hexdigest()=='203fef4934c30d5dd63ff351c54cd24077a4e11dc4a31578f3e4a4ea75347fc5'
