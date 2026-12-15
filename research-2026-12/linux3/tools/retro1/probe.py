"""Standalone ARM soft-float check, no hardware or user data attached."""
from pathlib import Path
import subprocess,sys,os,struct,zlib,hashlib,gzip,re,tarfile,io
root=Path(__file__).resolve().parents[2]
work=root/'runs/retro1'
sys.path.insert(0,str(root/'runs/v3d'))
from lab import ent
qemu=root.parent/'linux4/kit/qemu/qemu-system-arm.exe'
os.chdir(work)
def files():
 for f in sorted(Path('unpacked').glob('*/*')):
  if f.name=='mednafen':yield 'mednafen',f
  if '.so.' in f.name and not f.name.startswith(('libjacknet','libjackserver')):
   yield 'lib/'+re.match(r'.*\.so\.\d+',f.name)[0],f
  if f.name=='copyright':yield 'licenses/'+f.parent.name,f

def run(test='probe'):
 kernel=Path('../v4z/release/ZIMAGE').read_bytes()
 head=struct.pack(">7I4B32s",0x27051956,0,0,len(kernel),0x40008000,0x40008000,zlib.crc32(kernel),5,2,2,0,b"Z50")
 Path("uImage").write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
 args=[qemu,'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1450','-kernel','uImage','-initrd',test+'.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
 init="""#!/bin/busybox sh
B=/bin/busybox
$B mount -t devtmpfs devtmpfs /dev
$B mount -t proc proc /proc
$B mount -t sysfs sysfs /sys
$B mkdir -p /tmp /run/z50-log/Z50LINUX
$B ip link set lo up
echo TEST-START
$B sh /etc/z50-desktop/mount.sh /DESK3D.SFS /MEDIA3D.SFS || { echo MOUNT-FAIL; $B poweroff -f; }
root=/run/z50-x/root
$B mkdir -p $root/test
$B mount --bind /test $root/test
$B chroot $root /bin/sh /test/probe.sh
echo TEST-END
$B poweroff -f
"""
 extra=ent('check',init.encode(),0o100755)+ent('test',b'',0o40755)+ent('test/lib',b'',0o40755)
 for name,f in files():
  if not name.startswith('licenses/'):extra+=ent('test/'+name,f.read_bytes(),0o100755)
 if test=='gui':
  init=init.replace('$B chroot $root /bin/sh /test/probe.sh', '$B touch "$root/dev/uinput"\n$B mount -o bind /dev/uinput "$root/dev/uinput"\n$B chroot $root /bin/sh /test/probe.sh')
  init=init.replace('echo TEST-START' ,'echo TEST-START\n$B mkdir -p /run/z50-log/RETRO /run/z50-log/ROMS/NES\n$B cp /test/PLAYER.TGZ /run/z50-log/RETRO/\n$B cp /test/dummy.nes /run/z50-log/ROMS/NES/')
  extra=ent('check',init.encode(),0o100755)+ent('test',b'',0o40755)
 probe=r"""#!/bin/sh
export LD_LIBRARY_PATH=/test/lib HOME=/tmp MEDNAFEN_HOME=/tmp/med SDL_VIDEODRIVER=x11 DISPLAY=:0
mkdir /tmp/med
Xvfb :0 -screen 0 720x480x24 -nolisten tcp -extension GLX -displayfd 3 3>/tmp/ready &
for n in $(seq 1 80); do [ -s /tmp/ready ] && break; sleep .25; done
ldd /test/mednafen | grep 'not found'
/test/mednafen -help 2>&1 >/tmp/help;head -30 /tmp/help
if test -e /tmp/med/mednafen.cfg; then grep -E '^(md|nes|snes_faust)\.input\.port1\.|^video\.|^command\.(exit|save_state|load_state|pause)' /tmp/med/mednafen.cfg | head -130; fi
"""
 if test!='probe':
  probe=(root/'tools/retro1'/f'{test}.sh').read_text()
  for f in Path('testfiles').glob('*'):extra+=ent('test/'+f.name,f.read_bytes(),0o100755)
 extra+=ent('test/probe.sh',probe.encode(),0o100755)+ent('TRAILER!!!',b'',0)
 path=Path(test+'.gz')
 with path.open('wb') as fp:
  fp.write(Path('release/INITRD.GZ' if test=='gui' else '../v4z/release/INITRD.GZ').read_bytes()+gzip.compress(extra,1))
  fp.write(bytes(-fp.tell()%4))
  for f in ('DESK3D.SFS','MEDIA3D.SFS'):
   fp.write(ent(f,(Path('../v3d/release')/f).read_bytes()))
  fp.write(ent('TRAILER!!!',b'',0))
 with open(test+'.log','wb') as log:subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=300,check=True)
 print(Path(test+'.log').read_text(errors='replace')[:1000])
if __name__=='__main__':run(*(sys.argv[1:]))
