import sys,shutil,zipfile,os
from pathlib import Path
r=Path.cwd()
d=r.parent/'linux4'
def cp(a,b=None):
 a=Path(a); b=d/(b if b else a)
 b.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(a,b)
def inputs():
 for a in ['tools/'+n+'.py' for n in 'build_v3d build_v4 early_v4u early_v4w build_v4x build_v4y build_v4z post_v4z test_v4_stage test_v4w test_v4x test_v4z test_v4x_initrd test_post_v4z v4_sdr50 v4w_romtest'.split()]:
    cp(a)
 for name in 'boot/kernel-linux3.config boot/backup-v3d/System.map boot/backup-v3d/ZIMAGE runs/v4w/before/SAPP.BIN runs/v4w/before/LNXSTG.BIN runs/v4z/cc.py runs/v4/cc.py runs/v4/click.py runs/v4z/smoke.py runs/v4/headers.c runs/v4/zig.whl runs/v4/libc.so.6 runs/v4/ld-linux.so.3 runs/v4/libXft.so.2 runs/v4/libX11.so.6'.split():cp(name)
 for pattern in ['runs/v4w/release/*','userspace/quick/*.h','userspace/quick/media.c','initrd-src/*.go','initrd-src/*.bin','initrd-src/lcd_sequence.txt','initrd-src/go.mod','userspace/go.mod','userspace/*.go','userspace/cmd/z50play4k/*.bin','userspace/cmd/z50play4k/*.go','kernel/z50_h264_linux3.c','kernel/z50_banks.h','kernel/z50_media_uapi.h','runs/v3d/release/*.SFS']:
    for a in Path('.').glob(pattern):
        if a.is_file():cp(a)
 for n in ['init','movie','media','tests.arm']:cp('runs/v4z/'+n,'kit/prebuilt/'+n)
 with zipfile.ZipFile(d/'kit/include.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as f:
    for a in Path('runs/v4/include').rglob('*'):
        if a.is_file():f.write(a,a.relative_to('runs/v4').as_posix())
 print('inputs ok',flush=True)
 q=next(r.parent.glob('*/buildenv/z50-go-sdk/qemu/qemu-system-arm.exe'))
 for a in [q,*q.parent.glob('*.dll')]:cp(a,'kit/qemu/'+a.name)
 print('qemu ok',flush=True)
def py():
 p=Path(sys.prefix)
 for f in ['python.exe','python312.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt']:cp(p/f,'py/'+f)
 for f in (p/'DLLs').iterdir():
    if f.suffix in ['.dll','.pyd'] and 'tk' not in f.name:cp(f,'py/'+f.name)
 for n in ['capstone','unicorn','keystone']:
    for f in (p/'Lib/site-packages'/n).rglob('*'):
        if f.is_file() and f.suffix in ['.dll','.py','.pyd']:cp(f,'py/'+f.relative_to(p/'Lib/site-packages').as_posix())
 with zipfile.ZipFile(d/'py/python312.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    for root,dirs,files in os.walk(p/'Lib'):
        dirs[:]=[s for s in dirs if s not in ('site-packages','__pycache__','test','tests','idlelib','tkinter','turtledemo','ensurepip')]
        for f in files:
            a=Path(root)/f
            if a.suffix in ['.py','.txt','.pem']:z.write(a,a.relative_to(p/'Lib').as_posix())
 (d/'py/python312._pth').write_text('python312.zip\n.\n../tools\n')
 print('python ok',flush=True)
def go():
 p=Path('C:/tmp/z50-linux2-work/L-B-tools/gosdk/go')
 with zipfile.ZipFile(d/'kit/go.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as f:
    for a in p.rglob('*'):
        if a.is_file() and a.relative_to(p).parts[0] in ['VERSION','bin','pkg','src','lib','LICENSE','PATENTS','go.env']:
            f.write(a,'go/'+a.relative_to(p).as_posix())
 print('go ok',flush=True)
for n in sys.argv[1:]:globals()[n]()
