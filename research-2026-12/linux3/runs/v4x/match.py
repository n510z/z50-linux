from readcam import *
from checkquant import sps,pps,sc
import av,io,numpy as np
from PIL import Image,ImageDraw
jvt=sps[:4]+bytes([173,0])+sps[5:]
with Board() as b:
 d=pull(b,"/run/z50-log/DCIM/100NZ_50/DSC_0001.MOV",174675,19840570)
(p/'second-idr.bin').write_bytes(d)
out=Image.new("RGB",(960,540))
for i,body in enumerate([(p/'hd-start.bin').read_bytes()[655376:655376+174940],d]):
 data=b''
 while body:
  n=int.from_bytes(body[:4],'big')
  assert 0<n<=len(body)-4
  print(i,body[4]&31,n)
  data+=sc+body[4:4+n];body=body[4+n:]
 for j,seq in enumerate([sps,jvt]):
  with av.open(io.BytesIO(sc+seq+sc+pps+data),format="h264") as c:
   f=next(c.decode(video=0))
   if not i and j:
    y=f.to_ndarray()[:1080:8,::8]
    print('bank-match',y.tobytes()==(p/'flat.buf').read_bytes()[:32400])
   im=f.reformat(480,270,'rgb24').to_image()
   out.paste(im,(j*480,i*270))
out.save(p/'match.png')
