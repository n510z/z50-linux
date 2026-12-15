import socket,threading,hashlib
from pathlib import Path
from guest import run
d=Path(__file__).parent
for name in ('Image','zImage'):
 path='/w/r85-wifi-out/arch/arm/boot/'+name
 sha,size=run('sha256sum '+path+'; wc -c < '+path).decode().strip().removeprefix('# ').splitlines()[-2:]
 digest=sha.split()[0];n=int(size)
 if not 1000000<n<8000000:raise ValueError(size)
 data=bytearray()
 with socket.socket() as listener:
  listener.bind(('127.0.0.1',8465));listener.listen(1);listener.settimeout(30)
  def read():
   s,_=listener.accept()
   with s:
    s.settimeout(40)
    while len(data)<n:
     chunk=s.recv(min(65536,n-len(data)))
     if not chunk:break
     data.extend(chunk)
  t=threading.Thread(target=read);t.start()
  run('nc 10.0.2.2 8465 < '+path,180);t.join()
 if len(data)!=n or hashlib.sha256(data).hexdigest()!=digest:raise RuntimeError('transfer verification failed')
 if name=='Image' and b'first-frame' not in data:raise RuntimeError('missing final driver')
 (d/('drain-'+name+'.bin')).write_bytes(data);print(name,n,digest,flush=True)
