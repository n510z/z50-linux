from pathlib import Path
import lzma,urllib.request,hashlib,sys,re,io,tarfile,os
os.chdir(Path(__file__).resolve().parent)
base="https://deb.debian.org/debian/"
p=Path("Packages.xz")
if not p.exists():
 p.write_bytes(urllib.request.urlopen(base+'dists/bookworm/main/binary-armel/Packages.xz',timeout=55).read())
data=lzma.decompress(p.read_bytes()).decode('utf8')
for name in sys.argv[1:] or ['netsurf-gtk','netsurf-common']:
 s=data.split('\nPackage: '+name+'\n',1)[1].split('\n\n',1)[0]
 info=dict(a.split(': ',1) for a in s.splitlines() if ': ' in a and not a.startswith(' '))
 print(name,info['Filename'],info['SHA256'],info.get('Depends'),flush=True)
 deb=Path(name+'.deb')
 if not deb.exists():deb.write_bytes(urllib.request.urlopen(base+info['Filename'],timeout=45).read())
 b=deb.read_bytes()
 assert hashlib.sha256(b).hexdigest()==info['SHA256']
 pos=b.index(b'data.tar.')
 with tarfile.open(fileobj=io.BytesIO(b[pos+60:])) as tar:
  for f in tar:
   if f.isfile() and f.name.startswith(('./usr/bin/','./usr/share/netsurf','./usr/lib/','./usr/share/doc/')) and '..' not in f.name:
    dest=Path('net')/f.name
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_bytes(tar.extractfile(f).read())
 print('verified',name,flush=True)
