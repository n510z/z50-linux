from readcam import *
from checkquant import part,pps,sps,pack,sc
import av,io,numpy as np
def frames(data):
 with av.open(io.BytesIO(data),format="h264") as c:
  return [hashlib.sha256(f.to_ndarray().tobytes()).digest() for f in c.decode(video=0)]
original=part(sps)
one='1'+'000010000'+'1'*15
big='1'+'000010000'+'1'*63
newpps=b'\x68'+pack(format(0xce1f2c,'024b')[:19]+'1'+one*6+big*2+'11')
test=part(sps,newpps)
print(newpps.hex(),len(test),flush=True)
assert frames(original)==frames(test)
if __name__=='__main__':
 def remote(b,cmd):
  return b.cmd('sh chroot /run/z50-x/root /usr/bin/python3 -I -S -c "exec(__import__(\'base64\').b64decode(\''+base64.b64encode(cmd.encode()).decode()+'\'))" 3</dev/mem')
 with Board() as b:
  assert not b.cmd("sh pidof movie || true")
  b.sendfile=False
  f='/run/pps-x.264'
  c=base64.b64encode(sc+sps+sc+newpps).decode()
  b.check(f"sh (echo {c} | base64 -d; tail -c +49 /run/flat.264) > {f}; sha256sum {f}",hashlib.sha256(test).hexdigest())
  t=b.cmd('sh /etc/z50-desktop/movie -w 1920 -h 1088 -frames 12 -file '+f,30)
  print(t,flush=True)
  assert 'outputs=12' in t
  code="""import mmap,hashlib
a=mmap.mmap(3,0x200000,flags=1,prot=1,offset=0xb1000000)
print(hashlib.sha256(b''.join(a[j*1920:j*1920+1920:8] for j in range(0,1080,8))).hexdigest())"""
  print('camera',remote(b,code))
  print('incorrect',hashlib.sha256((p/'flat.buf').read_bytes()[:32400]).hexdigest())
  with av.open(io.BytesIO(original),format='h264') as c:
   for fr in c.decode(video=0):
    if fr.pict_type==1:print('expected',hashlib.sha256(fr.to_ndarray()[:1080:8,::8].tobytes()).hexdigest())
