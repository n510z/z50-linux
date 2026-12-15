from pathlib import Path
import sys
sys.path.insert(0,'../v3d')
from lab import ent, qemu
import subprocess,sys,gzip
kind=sys.argv[1]
test=kind.startswith('tests')
import zlib,struct
kernel=Path("release/ZIMAGE").read_bytes()
head=struct.pack(">7I4B32s",0x27051956,0,0,len(kernel),0x40008000,0x40008000,zlib.crc32(kernel),5,2,2,0,b"Z50")
Path("uImage").write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
args=[qemu.with_name('qemu-system-arm.exe'),'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1450','-kernel','uImage','-initrd',kind+'.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1 z50.testcpus=2','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
init='''#!/bin/busybox sh
set -e
B=/bin/busybox
$B mount -t devtmpfs devtmpfs /dev
$B mount -t proc proc /proc
$B mount -t sysfs sysfs /sys
$B mkdir -p /tmp /run/z50-log/Z50LINUX
$B ip link set lo up
'''
extra=b''
if kind=='nosd-u':
 args[args.index('-append')+1]+=' z50.logdev=/dev/mmcblk0p1'
 init+='''( $B sleep 25; echo NO-SD-END; $B poweroff -f ) &
exec /init
'''
elif test:
 extra+=ent('tests.arm',Path('tests.arm').read_bytes(),0o100755)
 init+='''cd /lib
/tests.arm -test.v && echo ARM-PASS || echo ARM-FAIL
$B poweroff -f
'''
else:
 folder='../v3d/release'
 for i,f in enumerate(['DESK93.SFS','MEDIA93.SFS'] if kind=='v3c' else ['DESK3D.SFS','MEDIA3D.SFS']):
  init+=f'$B mv /{f} /run/z50-log/{f}\n'
 extra+=ent('home.img',Path('../v3d/HOME95.IMG' if kind!='bad' else '../v3d/original/Z50LINUX/HOME95.IMG').read_bytes())
 init+='''$B mv /home.img /run/z50-log/Z50LINUX/HOME95.IMG
(
   root=/run/z50-x/root
   rt=$root/run/user/1000
   until [ -e "$rt/input-ready" ] && [ -e "$rt/wm-ready" ]; do $B sleep 1; done
   $B sleep 3
   echo 'move 5 6' > "$rt/pointer"
   echo 'button 1 1' > "$rt/pointer"
   echo 'move 217 159' > "$rt/pointer"
   echo 'button 1 0' > "$rt/pointer"
   $B sleep 1
   DISPLAY=:0 $B chroot "$root" /usr/bin/xdotool getmouselocation
   $B grep 'home/desktop\\|1000/cache' /proc/mounts || true
   $B od -An -N4 -tu4 "$rt/damage"
   export DISPLAY=:0 HOME=/home/desktop XDG_RUNTIME_DIR=/run/user/1000
   x() { $B chroot "$root" /usr/bin/xdotool "$@"; }
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/quick settings &
   $B sleep 4
   w=$(x search --onlyvisible --name "^Quick Settings" | $B head -n1)
   test -n "$w"
   x mousemove --window "$w" 180 10
   eval "$(x getmouselocation --shell)"
   echo content=$X,$Y
   xx=$X; yy=$((Y-30))
   x getwindowgeometry "$w"
   echo "move $xx $yy" > "$rt/pointer"
   $B sleep .3
   echo "button 1 1" > "$rt/pointer"
   for i in 6 12 18 24 30 36; do
       echo "move $((xx-i)) $yy" > "$rt/pointer"
       $B sleep .08
   done
   echo "button 1 0" > "$rt/pointer"
   $B sleep 1
   x getwindowgeometry "$w"
   x mousemove --window "$w" 180 10
   eval "$(x getmouselocation --shell)"
   echo moved=$X,$Y
   test "$X" -lt "$((xx-10))" && echo DRAG-PASS
   x key Escape
   echo X11-CHECK-END
   $B poweroff -f
) &
exec /init
'''
extra+=ent('check',init.encode(),0o100755)+ent('TRAILER!!!',b'',0)
Path(kind+'.gz').write_bytes(Path('original/INITRD.GZ' if kind=='v3c' else 'release/INITRD.GZ').read_bytes()+gzip.compress(extra,1))
if not test and kind!='nosd-u':
 with open(kind+'.gz','ab') as fp:
  fp.write(bytes(-fp.tell()%4))
  for f in ('DESK3D.SFS','MEDIA3D.SFS'):
   fp.write(ent(f,(Path(folder)/f).read_bytes()))
  fp.write(ent('TRAILER!!!',b'',0))
with open(kind+'.log','wb') as log:
 try:
  subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=660)
 except subprocess.TimeoutExpired: print("Timed out")
print(Path(kind+'.log').read_text(errors='replace')[-1900:])
