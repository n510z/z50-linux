from pathlib import Path
import tarfile,hashlib,json,zipfile,sys
r=Path('../linux4')
def sha(f):
 with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
if 'tar' in sys.argv:
 for name,need in [('compiler',['bin/sh','bin/busybox','usr/bin/nproc','usr/bin/gcc','usr/bin/arm-none-eabi-gcc','usr/bin/make','etc/wsl.conf','usr/bin/perl','lib/ld-musl-x86_64.so.1']),('sources',['w/linux3-out/.config','w/linux3-out/drivers/soc/z50_h264_linux3.o','w/r76-src/Makefile','w/r76-src/drivers/soc/z50_banks.h','w/r76-src/arch/arm/mach-milbeaut/z50-stages.c'])]:
  seen=set();cnt=0
  with tarfile.open(r/('kit/'+name+'.tar.gz'),'r|gz') as f:
    for i in f:
        assert not i.name.startswith('/') and '..' not in i.name.split('/') and i.name!='w/r76-src/.git',i.name
        if i.name in need and i.isfile():
            h=hashlib.sha256(f.extractfile(i).read()).hexdigest()
            if i.name.endswith('/.config'):assert h==sha(r/'boot/kernel-linux3.config')
            if i.name.endswith('/z50_h264_linux3.o'):assert h==sha(Path('runs/v4z/driver.o'))
        seen.add(i.name)
        if i.name.startswith('w/linux3-out/') and i.name.endswith('.o') and i.size:cnt+=1
  print(name,len(seen),cnt,set(need)-seen,flush=True)
  assert not (set(need)-seen)
if 'hash' in sys.argv:
 def database(files,name):
    db={p.relative_to(r).as_posix():sha(p) for p in sorted(files)}
    (r/'kit'/name).write_text(json.dumps(db,indent=1,ensure_ascii=False),encoding='utf8')
    print(len(db),name,flush=True)
 database([p for folder in ('initrd-src','userspace') for p in (r/folder).rglob('*') if p.is_file() and p.suffix in ('.go','.h','.c','.bin','.txt','.mod')],'app-inputs.json')
 database([p for folder in ('kit','py','boot','runs/v4w','runs/v3d','runs/v4') for p in (r/folder).rglob('*') if p.is_file() and p.name not in ('alpine.tar.gz','sha256.json') and not p.name.endswith('.part')],'sha256.json')
