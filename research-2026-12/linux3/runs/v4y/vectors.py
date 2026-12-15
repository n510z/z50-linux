import av,numpy as np
from pathlib import Path
p=Path('runs/v4y')
for path in [Path('runs/v4x/SINTEL-A1080.MP4'),p/'SINTEL1080.MP4']:
 with av.open(str(path)) as c:
  v=c.streams.video[0]
  v.codec_context.options={'flags2':'+export_mvs'}
  maxes=[];counts=[]
  for i,f in enumerate(c.decode(video=0)):
   a=f.side_data.get('MOTION_VECTORS')
   if a is None:continue
   m=a.to_ndarray()
   y=abs(m['motion_y']/m['motion_scale'])
   counts.append(int(np.sum(y>12)))
   maxes.append((i,y.max()))
  assert len(maxes)==414
  print(path.name,'max',max(v for i,v in maxes),'frames>12',sum(x>0 for x in counts),'vectors>12',sum(counts),'max 12-14s',max(v for i,v in maxes if 288<=i<336),flush=True)
