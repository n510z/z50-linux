from pathlib import Path
import av,hashlib
from fractions import Fraction
p=Path(__file__).resolve().parent
src=p/'sintel_trailer-1080p.mp4'
credit='Sintel trailer © Blender Foundation | durian.blender.org | CC BY 3.0 | excerpt 17-35s, silent H264 test'
def encode(w,h,cqm):
 path=p/('SINTEL-A'+str(h)+'.MP4')
 with av.open(str(src)) as c,av.open(str(path),'w') as out:
  out.metadata.update(title='Sintel - motion test',comment=credit,artist='Blender Foundation',copyright='Blender Foundation, CC BY 3.0')
  stream=out.add_stream('libx264',rate=24)
  stream.width=w;stream.height=h;stream.pix_fmt='yuv420p'
  stream.options={'preset':'veryfast','crf':'24','x264-params':'cqm='+cqm+':keyint=24:min-keyint=24:scenecut=0:open-gop=0:cabac=0:weightp=0:weightb=0:ref=1:bframes=0:level=4.2:b-pyramid=none:aud=1:threads=4'}
  for i,f in enumerate(c.decode(video=0)):
   if i<17*24:continue
   if i>=35*24:break
   v=f.reformat(w,h,'yuv420p')
   v.pts=i-17*24;v.time_base=Fraction(1,24);v.pict_type=0
   for pkt in stream.encode(v):out.mux(pkt)
  for pkt in stream.encode():out.mux(pkt)
 with av.open(str(path)) as c:
  s=c.streams.video[0]
  print(s,s.frames,s.average_rate,s.codec_context.extradata.hex(),c.duration,flush=True)
  n=0
  for f in c.decode(video=0):
   assert abs(f.time-n/24)<0.0001
   n+=1
  assert n==432
  print(path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':encode(1920,1080,'jvt')
