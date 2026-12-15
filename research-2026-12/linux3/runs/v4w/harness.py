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
if kind=='nosd-w':
 args[args.index('-append')+1]+=' z50.logdev=/dev/mmcblk0p1'
 init+='''( $B sleep 25; echo NO-SD-END; $B poweroff -f ) &
exec /init
'''
elif test:
 extra+=ent('tests.arm',Path('tests.arm').read_bytes(),0o100755)
 extra+=ent("WIFI4V.BIN.test",Path("release/WIFI4V.BIN").read_bytes())
 init+='''$B mv /WIFI4V.BIN.test /run/z50-log/
export TEST_WIFI_PACKAGE=1
cd /lib
/tests.arm -test.v && echo ARM-PASS || echo ARM-FAIL
$B poweroff -f
'''
else:
 folder='../v3d/release'
 for i,f in enumerate(['DESK93.SFS','MEDIA93.SFS'] if kind=='v3c' else ['DESK3D.SFS','MEDIA3D.SFS']):
  init+=f'$B mv /{f} /run/z50-log/{f}\n'
 extra+=ent("APPS4W.BIN",Path("release/APPS4W.BIN").read_bytes())
 init+='$B mv /APPS4W.BIN /run/z50-log/\n'
 extra+=ent("SURF4V.TGZ",Path("release/SURF4V.TGZ").read_bytes())
 init+='$B mv /SURF4V.TGZ /run/z50-log/\n'
 src=Path('../v4w')
 raw=bytearray(int((src/'hd-length.txt').read_text()))
 raw[:1600000]=(src/'hd-start.bin').read_bytes()[:1600000]
 raw[-260000:]=(src/'hd-end.bin').read_bytes()
 extra+=ent('color.mov',bytes(raw),0o100644)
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
   for app in settings files; do
       $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/quick $app --probe || exit 1
   done
   $B od -An -N4 -tu4 "$rt/damage"
   $B ps | $B grep /opt/z50/input
   x() { $B chroot "$root" /usr/bin/xdotool "$@"; }
   for pair in "588 settings" "359 files"; do
       set -- $pair
       $B sleep 3
       echo "move $1 365" > "$rt/pointer"
       $B sleep 1
       x getmouselocation
       echo "button 1 1" > "$rt/pointer"
       $B sleep .2
       echo "button 1 0" > "$rt/pointer"
       for try in 1 2 3 4 5 6 7 8 9 10; do
           $B sleep 2
           w=$(x search --onlyvisible --name "^Quick " | $B head -n1)
           [ -z "$w" ] || break
       done
       [ -n "$w" ] || { echo NO-WINDOW-$2; $B poweroff -f; exit 1; }
       $B sleep 2
       x getwindowname "$w"
       eval "$(x getwindowgeometry --shell "$w")"
       echo "panel $2 $w $X $Y"
       if [ "$2" = settings ]; then
           x mousemove --window "$w" 540 80
           x getmouselocation
           x click 1
           $B sleep 1
           $B ls -l "$rt/pointer-speed"
           x mousemove --window "$w" 310 80
           x click 1
           $B sleep 1
           echo "precise=$($B cat "$rt/pointer-speed")"
           x mousemove --window "$w" 540 80
           eval "$(x getmouselocation --shell)"
           echo "click $X $Y" > "$rt/pointer"
           $B sleep 1
           test "$($B cat "$rt/pointer-speed")" = 2 && echo SPEED-PASS
       else
           echo "click $((X+240)) $((Y+22))" > "$rt/pointer"
           $B sleep 1
           x key F5
       fi
       x key Escape
       $B sleep 3
       if x search --onlyvisible --name '^Quick '; then echo CLOSE-FAIL; else echo CLOSE-PASS; fi
   done
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/reader --probe
   x mousemove 640 456; $B sleep .5; x mousedown 1; $B sleep .3; x mouseup 1
   $B sleep 6
   if x search --onlyvisible --name '^Z50 Keys$'; then
        x mousemove 44 405 click 1
        $B sleep .5
        x mousemove 640 456; $B sleep .5; x mousedown 1; $B sleep .3; x mouseup 1
        $B sleep 2
        if ! x search --onlyvisible --name '^Z50 Keys$'; then echo KEYS-PASS; fi
   fi
   $B touch "$root/tmp/test.mov"
   $B mount -o bind /color.mov "$root/tmp/test.mov"
   movie() { $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/movie -file /tmp/test.mov -frames 4 "$@"; }
   movie -movie -probe || echo PROBE-FAIL
   if movie -color > /run/color.raw; then
       $B sha256sum /run/color.raw
       if [ "$($B wc -c < /run/color.raw)" = 4654112 ]; then echo COLOR-PASS; fi
   else echo COLOR-FAIL; fi
   echo X11-CHECK-END
   $B poweroff -f
) &
exec /init
'''
extra+=ent('check',init.encode(),0o100755)+ent('TRAILER!!!',b'',0)
Path(kind+'.gz').write_bytes(Path('original/INITRD.GZ' if kind=='v3c' else 'release/INITRD.GZ').read_bytes()+gzip.compress(extra,1))
if not test and kind!='nosd-w':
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
