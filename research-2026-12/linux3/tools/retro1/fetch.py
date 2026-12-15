import lzma,hashlib,pathlib,re,io,tarfile,urllib.request,sys,json,os,concurrent.futures
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=root/'runs/retro1'
os.chdir(out)
info=Path('packages.json')
if not info.exists():
 db={}
 for entry in lzma.decompress((root/'runs/v4v/Packages.xz').read_bytes()).decode().split('\n\n'):
  row=dict(re.findall('^(Package|SHA256|Filename|Depends): (.*)$',entry,re.M))
  if 'Package' in row and 'SHA256' in row:db[row['Package']]=[row[k] for k in ('Filename','SHA256')]
 info.write_text(json.dumps(db))
db=json.loads(info.read_bytes())
def get(n):
 path,h=db[n]
 f=Path(n+'.deb')
 if not f.exists():
  data=urllib.request.urlopen('https://deb.debian.org/debian/'+path,timeout=35).read()
  if hashlib.sha256(data).hexdigest()!=h:raise ValueError(n)
  f.write_bytes(data)
 data=f.read_bytes()
 if hashlib.sha256(data).hexdigest()!=h:raise ValueError(n)
 print(n,h,flush=True)
 start=data.index(b'data.tar.')
 with tarfile.open(fileobj=io.BytesIO(data[start+60:])) as t:
  for o in t:
   if not o.isfile():continue
   name=Path(o.name).name
   if o.name=='./usr/games/mednafen' or '.so.' in name or name in ('copyright','ChangeLog','ChangeLog.gz') or ('/doc/mednafen/' in o.name and name.endswith('.html')):
    d=Path('unpacked')/n
    d.mkdir(parents=True,exist_ok=True)
    (d/name).write_bytes(t.extractfile(o).read())
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(get,sys.argv[1:]))
