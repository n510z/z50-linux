from pathlib import Path
import sys,base64,struct,time,av
sys.path.insert(0,'tools')
from v4_usb import Board
p=Path('runs/v4w')
f='/run/z50-log/DCIM/100NZ_50/DSC_0001.MOV'
with Board() as b:
 n=int(b.cmd("sh stat -c '%s' "+f))
 data=bytearray(n)
 chunk=22080
 for i in list(range(0,8200000,chunk))+list(range(n//chunk*chunk-12*chunk,n,chunk)):
  for attempt in range(4):
   try:
    raw=base64.b64decode(b.cmd(f"sh dd if={f} bs={chunk} skip={i//chunk} count=1 2>/dev/null|base64"))
    assert len(raw)==min(n-i,chunk)
    data[i:i+len(raw)]=raw
    break
   except Exception:
    if attempt==3:raise
  if not i%(chunk*50):print(i,flush=True)
import io
(p/'hd-start.bin').write_bytes(data[:8220000])
(p/'hd-end.bin').write_bytes(data[-260000:])
(p/'hd-length.txt').write_text(str(n))
with av.open(io.BytesIO(data)) as c:
 print(c.streams.video[0],c.streams.video[0].codec_context.extradata.hex())
 for i,frame in enumerate(c.decode(video=0)):
  if i in [0,10,30,59,90,98,99,100]:
   frame.reformat(480,270,'rgb24').to_image().save(p/('ref%d.png'%i))
  if i==100:break
