from readcam import *
from PIL import Image,ImageDraw
import struct
code="""import sys,zlib,struct
arr=[]
while True:
 data=sys.stdin.buffer.read(8+720*404*4)
 if not data:break
 print(struct.unpack('<ii',data[:8]))
 arr.append(b''.join(data[8+j*2880+k:8+(j+1)*2880:16] for j in range(0,404,4) for k in (2,1,0)))
open('/tmp/ref-x.z','wb').write(zlib.compress(b''.join(arr),1))"""
with Board() as b:
 table=pull(b,'/run/z50-log/H09TABLE.BIN',4116)
 (p/'table.bin').write_bytes(table)
 print(hex(zlib.crc32(table[20:])),table[20:85].hex(),flush=True)
 f='/run/z50-x/root/tmp/ref-x.z'
 raw=zlib.decompress(pull(b,f,int(b.cmd('sh stat -c %s '+f))))
 import numpy as np
 a=np.frombuffer(raw,dtype='u1').reshape(-1,101,3,180).transpose(0,1,3,2)
 out=Image.new("RGB",(720,101*((len(a)+3)//4)))
 for i,v in enumerate(a):out.paste(Image.fromarray(v),(i%4*180,i//4*101))
 out.save(p/'ref.png')
