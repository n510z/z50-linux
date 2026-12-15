"""Run an isolated, disposable desktop in ARM QEMU. No physical drive is attached."""
from pathlib import Path
import tarfile, io, sys, tempfile, subprocess, zipfile, struct, zlib, re
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'runs/v3d'))
from lab import ent,qemu
from stage_b_export import manifest,digest
def prepare(release,anchor):
    root=Path(tempfile.gettempdir())/'z50-sega33-lab'
    root.mkdir(exist_ok=True)
    base=manifest(R/'tools/v33B-SHA256.txt')
    files={}
    for n in ('ZIMAGE','APPS4Z.BIN','SURF4V.TGZ','WIFI4V.BIN'):
        for f in (R/'runs/v4z/release'/n,R/'runs/v4z/Image' if n=='ZIMAGE' else R/'runs/v4w/release'/n,R.parent/'linux4/runs/v4z/release'/n,Path(anchor)/n):
            if f.is_file() and digest(data:=f.read_bytes())==base[n]:
                files[n]=data
                break
        assert n in files,n
    with zipfile.ZipFile(release) as z:
        for name,h in manifest(release.parent/'SHA256.txt').items():
            data=z.read(name)
            assert digest(data)==h
            files[name]=data
    kernel=files['ZIMAGE']
    head=struct.pack(">7I4B32s",0x27051956,0,0,len(kernel),0x40008000,0x40008000,zlib.crc32(kernel),5,2,2,0,b'Z50')
    (root/'uImage').write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
    return root,files

def boot(root,files,release,init,sink,extra,suffix=''):
    args=[qemu,'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1450','-kernel','uImage','-initrd','test.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1 z50.testcpus=2','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
    log=root/(release.stem+suffix+'.log')
    print(log,flush=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        d=Path(tmp)
        args[args.index('uImage')]=str(root/'uImage')
        with (d/'test.gz').open('wb') as fp:
            fp.write(files['INITRD.GZ'])
            fp.write(bytes(-fp.tell()%4))
            for n,data in [('check',init.encode()),('sink.py',sink.encode()),*extra,('PLAYER.TGZ',files['RETRO/PLAYER.TGZ']),('home.img',(R/'runs/v3d/HOME95.IMG').read_bytes()),*[(n+('.test' if n.startswith('WIFI') else ''),files[n]) for n in ('APPS4Z.BIN','SURF4V.TGZ','WIFI4V.BIN')]]:
                fp.write(ent(n,data,0o100755 if n=='check' else 0o100644))
            for n in ('DESK3D.SFS','MEDIA3D.SFS'):
                fp.write(ent(n,(R/'runs/v3d/release'/n).read_bytes()))
            fp.write(ent('TRAILER!!!',b'',0))
        with log.open('wb') as f:
            subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT,timeout=370,check=True)
    out=log.read_text(errors='replace')
    return out
