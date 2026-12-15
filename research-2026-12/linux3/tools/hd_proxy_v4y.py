"""Build the same silent 17..35 s CC BY excerpt with the Z50 motion limit."""
from pathlib import Path
from fractions import Fraction
import av,os,subprocess,hashlib
r=Path(__file__).resolve().parents[1]
p=r/'runs/v4y'
src=p/'source.mov'
raw=p/'proxy.264'
out=p/'DSC_0001-HD.MP4'
def encode():
 args=[str(r/'tools/x264-z50/x264-z50.exe')]+('--input-res 1920x1080 --fps 30000/1001 --input-csp i420 --range tv --input-range tv --threads 4 --preset veryfast --crf 19 --profile high --level 4.2 --no-cabac --bframes 0 --ref 1 --keyint 30 --min-keyint 30 --no-scenecut --aud --slices 1 --weightp 0 --cqm jvt --no-progress -o').split()+[str(raw),'-']
 with av.open(str(src)) as c,subprocess.Popen(args,stdin=subprocess.PIPE,env={**os.environ,'X264_MVY':'12','TMP':str(p),'TEMP':str(p)}) as proc:
  for i,f in enumerate(c.decode(video=0)):
   if i%2: continue

   proc.stdin.write(f.to_ndarray(format='yuv420p').tobytes())
  proc.stdin.close()
  assert proc.wait()==0
def mux():
 with av.open(str(raw),format='h264') as c,av.open(str(out),'w') as o:
  o.metadata.update(title='Z50 compatible video preview')
  s=o.add_stream_from_template(c.streams.video[0])
  s.time_base=Fraction(1001,30000)
  for i,q in enumerate(c.demux(video=0)):
   if not q.size:continue
   q.stream=s;q.pts=q.dts=i;q.duration=1;q.time_base=Fraction(1001,30000)
   o.mux(q)
 with av.open(str(out)) as c:
  v=c.streams.video[0]
  print(v,v.frames,v.average_rate,v.codec_context.extradata.hex(),c.duration)
  assert v.frames==300 and v.average_rate==Fraction(30000,1001)
  for i,f in enumerate(c.decode(video=0)):assert abs(f.time-i*1001/30000)<.0001
  assert i==299
 print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':
 import time
 for t in range(240):
  if src.stat().st_size==32611114:break
  time.sleep(2)
 assert hashlib.sha256(src.read_bytes()).hexdigest()=='7afe3d70e1dcd8f6cfef6242c55022e906ac6485a937c5107decec08e44a9f92'
 encode();mux()
