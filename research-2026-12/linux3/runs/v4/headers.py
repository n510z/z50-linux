import urllib.request as u,lzma,hashlib,tarfile,io,pathlib,re
base='https://deb.debian.org/debian/'
s=lzma.decompress(u.urlopen(base+'dists/bookworm/main/binary-armel/Packages.xz').read()).decode()
for name in ['libx11-dev','x11proto-dev','libxdamage-dev','libxfixes-dev','libxtst-dev','libxext-dev','libxrender-dev','libxft-dev']:
 d=next(x for x in s.split('\n\n') if x.startswith('Package: '+name+'\n'))
 h=dict(line.split(': ',1) for line in d.splitlines() if ': ' in line)
 blob=u.urlopen(base+h['Filename']).read()
 assert hashlib.sha256(blob).hexdigest()==h['SHA256']
 print(name,h['Version'],flush=True)
 pos=8
 while pos<len(blob):
  n=int(blob[pos+48:pos+58])
  if blob[pos:pos+8]==b'data.tar':
   t=tarfile.open(fileobj=io.BytesIO(blob[pos+60:pos+60+n]))
   for a in t:
    if a.isfile() and '/include/' in a.name and a.name.endswith(('.h','.h.in')):
     p=pathlib.Path('include')/a.name.split('/include/',1)[1]
     assert p.resolve().is_relative_to(pathlib.Path('include').resolve())
     p.parent.mkdir(exist_ok=True,parents=True)
     p.write_bytes(t.extractfile(a).read())
  pos+=60+n+(n%2)
