from pathlib import Path
import sys,base64,zlib,hashlib
sys.path[:0]=['tools','runs/v4w']
from v4_usb import Board
p=Path('runs/v4x')
def pull(b,f,n,start=0):
 data=bytearray()
 chunk=4608
 for i in range(start//chunk*chunk,n+start,chunk):
  for attempt in range(4):
   try:
    v=b.cmd(f"sh dd if={f} bs={chunk} skip={i//chunk} count=1 2>/dev/null|base64",5)
    d=base64.b64decode(v)
    assert len(d)>=min(chunk,n+start-i)
    data+=d
    break
   except Exception:
    if attempt==3:raise
 return data[start%chunk:start%chunk+n]
if __name__=='__main__':
 f='/run/z50-x/root/tmp/frame-z50.z'
 with Board() as b:
  d=pull(b,f,int(b.cmd('sh stat -c %s '+f)))
 (p/'flat.buf').write_bytes(zlib.decompress(d))
 import measure
 measure.p=p
 for s in ['hd-length.txt','hd-start.bin','hd-end.bin']:(p/s).write_bytes((Path('runs/v4w')/s).read_bytes())
 measure.compare('flat')
