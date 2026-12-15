"""Package desktop scripts and standalone runtime for v4z. No kernel build."""
from pathlib import Path
import sys,io,gzip,tarfile,hashlib,struct,zlib,json,shutil
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import early2
from build_v3d import pack,patch_chain,records
from build_v4 import check_stage
from probe import work,files
src=early2.src
out=work/'release'
def sha(b):return hashlib.sha256(b).hexdigest()
def prepare():
 out.mkdir(exist_ok=True)
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w',format=tarfile.GNU_FORMAT) as ar:
  for name,f in files():
   b=f.read_bytes()
   if not name.startswith('licenses/'):
    assert b[:5]==b'\x7fELF\x01' and b[18:20]==b'\x28\x00'
   o=tarfile.TarInfo(name)
   o.size=len(b)
   o.mode=0o755 if name=='mednafen' else 0o644
   ar.addfile(o,io.BytesIO(b))
 archive=gzip.compress(stream.getvalue(),compresslevel=3,mtime=0)
 assert len(archive)<8388608
 (out/'PLAYER.TGZ').write_bytes(archive)
 shutil.copyfile(out/'PLAYER.TGZ',work/'testfiles/PLAYER.TGZ')
 base=(src/'INITRD.GZ').read_bytes()
 old={n:b for n,_,b in records(gzip.decompress(base))}
 pre='etc/z50-desktop/'
 mount=old[pre+'mount.sh'].decode()
 menu=old[pre+'jwmrc'].decode()
 from native import extend
 mount,menu=extend(mount,menu,(work/'retro').read_bytes(),archive)
 (work/'mount-extended.sh').write_bytes(mount.encode())
 ram=pack(base,{pre+'mount.sh':mount.encode(),pre+'jwmrc':menu.encode()})
 new={n:b for n,_,b in records(gzip.decompress(ram))}
 assert set(new)==set(old) and {k for k in old if new[k]!=old[k]}=={pre+'mount.sh',pre+'jwmrc'}
 assert len(ram)<len(base)+20000
 stage,stub,layout=early2.build()
 dtb=bytearray((src/'Z50.DTB').read_bytes())
 assert struct.unpack_from('>I',dtb,0xf0)[0]==0xa8100000+len(base)
 struct.pack_into('>I',dtb,0xf0,0xa8100000+len(ram))
 struct.pack_into('<I',stage,0x1b8c,zlib.crc32(ram))
 stage[0x1b90:0x1b94]=ram[:4]
 patch_chain(dtb,ram,stage,stub)
 check_stage((src/'ZIMAGE').read_bytes(),ram,stub,stage,dtb)
 for n,b in [('SAPP.BIN',stub),('LNXSTG.BIN',stage),('Z50.DTB',dtb),('INITRD.GZ',ram)]:
  (out/n).write_bytes(b)
 manifest={n:sha((out/n).read_bytes()) for n in ['SAPP.BIN','LNXSTG.BIN','INITRD.GZ','Z50.DTB','PLAYER.TGZ']}
 (work/'manifest.json').write_text(json.dumps(manifest,indent=2))
 print('initrd',len(base),'->',len(ram),'on-demand archive',len(archive))
 print(manifest)
if __name__=='__main__':prepare()
