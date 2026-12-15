from pathlib import Path
import tarfile,io
kit=Path('../linux4/kit')
with tarfile.open(kit/'alpine.tar.gz','r:gz') as old,tarfile.open(kit/'compiler.tar.gz','w:gz',format=tarfile.GNU_FORMAT,compresslevel=1) as new:
    seen=set()
    for n in ['etc','root','lib','mnt','tmp','dev','proc','sys','home','run','var','var/tmp','w','opt','srv','media']:
        item=tarfile.TarInfo(n);item.type=tarfile.DIRTYPE;item.mode=0o1777 if 'tmp' in n else 0o755
        new.addfile(item)
    for n,b in [('etc/wsl.conf',b'[user]\ndefault=root\n[interop]\nappendWindowsPath=false\n[automount]\nenabled=true\n'),('etc/hosts',b'127.0.0.1 localhost\n'),('etc/resolv.conf',b'')]:
        item=tarfile.TarInfo(n);item.size=len(b);item.mode=0o644
        new.addfile(item,io.BytesIO(b))
    for item in old:
        assert not item.name.startswith('/') and '..' not in item.name.split('/')
        seen.add(item.name)
        new.addfile(item,old.extractfile(item) if item.isfile() else None)
    for n in ['bin/sh','bin/busybox','usr/bin/arm-none-eabi-gcc','usr/bin/make','etc/passwd','lib/ld-musl-x86_64.so.1']:assert n in seen,n
    print("ROOTFS-PASS",len(seen))
