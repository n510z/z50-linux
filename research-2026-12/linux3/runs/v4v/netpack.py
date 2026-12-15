from pathlib import Path
import tarfile,io,gzip,hashlib,re
p=Path(__file__).resolve().parent
data=(p/'net/usr/bin/netsurf-gtk').read_bytes()
print([s.decode()[:65] for s in re.findall(rb'[ -~]{5,}',data) if any(t in s.lower() for t in (b'duktape',b'javascript',b'window_width',b'resourcepath'))][:20])
dst=p/'SURF4V.TGZ'
stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.GNU_FORMAT) as t:
 for f in sorted((p/'net').rglob('*')):
  if not f.is_file():continue
  name=f.relative_to(p/'net').as_posix()
  if '/doc/' in name and f.name!='copyright':continue
  obj=tarfile.TarInfo(name);obj.size=f.stat().st_size;obj.mode=0o755 if '/bin/' in name else 0o644
  with f.open('rb') as fp:t.addfile(obj,fp)
dst.write_bytes(gzip.compress(stream.getvalue(),6,mtime=0))
print(len(stream.getvalue()),dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest(),flush=True)
