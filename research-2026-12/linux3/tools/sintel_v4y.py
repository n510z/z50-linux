"""Build the same silent 17..35 s CC BY excerpt with the Z50 motion limit."""
from pathlib import Path
from fractions import Fraction
import av,os,subprocess,hashlib
r=Path(__file__).resolve().parents[1]
p=r/'runs/v4y'
src=r/'runs/v4x/sintel_trailer-1080p.mp4'
raw=p/'motion12.264'
out=p/'SINTEL1080.MP4'
def encode():
 args=[str(r/'tools/x264-z50/x264-z50.exe')]+('--input-res 1920x1080 --fps 24 --input-csp i420 --range tv --input-range tv --threads 4 --preset veryfast --crf 24 --profile high --level 4.2 --no-cabac --bframes 0 --ref 1 --keyint 24 --min-keyint 24 --no-scenecut --aud --slices 1 --weightp 0 --cqm jvt --no-progress -o').split()+[str(raw),'-']
 with av.open(str(src)) as c,subprocess.Popen(args,stdin=subprocess.PIPE,env={**os.environ,'X264_MVY':'12','TMP':str(p),'TEMP':str(p)}) as proc:
  for i,f in enumerate(c.decode(video=0)):
   if i<17*24: continue
   if i>=35*24: break
   proc.stdin.write(f.to_ndarray(format='yuv420p').tobytes())
  proc.stdin.close()
  assert proc.wait()==0
def mux():
 with av.open(str(raw),format='h264') as c,av.open(str(out),'w') as o:
  o.metadata.update(title='Sintel - motion test',comment='Sintel trailer © Blender Foundation | durian.blender.org | CC BY 3.0 | 17-35 s silent excerpt, Z50 MVY12',artist='Blender Foundation',copyright='Blender Foundation, CC BY 3.0')
  s=o.add_stream_from_template(c.streams.video[0])
  s.time_base=Fraction(1,24)
  for i,q in enumerate(c.demux(video=0)):
   if not q.size:continue
   q.stream=s;q.pts=q.dts=i;q.duration=1;q.time_base=Fraction(1,24)
   o.mux(q)
 with av.open(str(out)) as c:
  v=c.streams.video[0]
  print(v,v.frames,v.average_rate,v.codec_context.extradata.hex(),c.duration)
  assert v.frames==432 and v.average_rate==24
  for i,f in enumerate(c.decode(video=0)):assert abs(f.time-i/24)<.0001
  assert i==431
 print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':encode();mux()
