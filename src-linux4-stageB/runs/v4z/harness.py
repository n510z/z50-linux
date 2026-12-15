from pathlib import Path
import sys
sys.path.insert(0,'../v3d')
from lab import ent, qemu
import subprocess,sys,gzip
kind=sys.argv[1]
test=kind.startswith('tests')
import zlib,struct
kernel=Path("../v4z/release/ZIMAGE").read_bytes()
head=struct.pack(">7I4B32s",0x27051956,0,0,len(kernel),0x40008000,0x40008000,zlib.crc32(kernel),5,2,2,0,b"Z50")
Path("uImage-z").write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
args=[qemu.with_name('qemu-system-arm.exe'),'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1450','-kernel','uImage-z','-initrd',kind+'.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1 z50.testcpus=2','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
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
if kind=='nosd-z':
 args[args.index('-append')+1]+=' z50.logdev=/dev/mmcblk0p1'
 init+='''( $B sleep 25; echo NO-SD-END; $B poweroff -f ) &
exec /init
'''
elif test:
 extra+=ent('tests.arm',Path('../v4z/tests.arm').read_bytes(),0o100755)
 extra+=ent("WIFI4V.BIN.test",Path("../v4z/release/WIFI4V.BIN").read_bytes())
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
 extra+=ent("APPS4Z.BIN",Path("../v4z/release/APPS4Z.BIN").read_bytes())
 init+='$B mv /APPS4Z.BIN /run/z50-log/\n'
 extra+=ent("SURF4V.TGZ",Path("../v4z/release/SURF4V.TGZ").read_bytes())
 init+='$B mv /SURF4V.TGZ /run/z50-log/\n'
 sys.path.insert(0,'../../tools/audio31')
 from tone32 import tone
 rom=tone()
 extra+=ent('capture32.py',Path('../../tools/audio31/capture32.py').read_bytes(),0o100644)
 extra+=ent('test25.sfc',bytes(rom),0o100644)
 extra+=ent('snes25',Path('../retro1/snes25').read_bytes(),0o100755)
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
   for pair in "430 settings" "240 files"; do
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
   # JWM needs the pointer to enter the tray before the press. A combined
   # mousemove/click can arrive before the tray has processed the crossing.
   echo RETRO-OPEN
   x mousemove 598 365
   $B sleep 1
   x getmouselocation
   x mousedown 1
   $B sleep .4
   x mouseup 1
   for try in 1 2 3 4 5 6 7 8 9 10; do
       $B sleep 1
       retro=$(x search --onlyvisible --name '^Z50 Retro$' | $B head -n1)
       [ -z "$retro" ] || break
   done
   if [ -n "$retro" ]; then
       x getwindowgeometry "$retro"
       for pt in "316 69" "65 72" "522 308"; do
           set -- $pt
           x mousemove --window "$retro" "$1" "$2"
           $B sleep .3
           x mousedown 1
           $B sleep .2
           x mouseup 1
           $B sleep 1
       done
       map="$root/home/desktop/.z50-buttons-NES"
       if [ -f "$map" ] && [ "$($B wc -c < "$map")" = 9 ] && [ "$($B od -An -tu1 -N1 "$map" | $B tr -d ' ')" = 2 ]; then
           echo RETRO-KEYS-PASS
       else
           echo RETRO-KEYS-FAILED
           $B ls -l "$map" || true
       fi
       x key alt+F4
       for try in 1 2 3 4 5; do
           $B sleep 1
           if ! x search --onlyvisible --name '^Z50 Retro$'; then echo RETRO-EXIT-PASS; break; fi
       done
   else
       echo RETRO-WINDOW-MISSING
       $B ls -l "$root/opt/z50/retro" || true
       x search --onlyvisible --name . getwindowname %@ || true
   fi
   $B cp /capture32.py "$root/tmp/capture32.py"
   $B chroot "$root" /usr/bin/python3 -B /tmp/capture32.py >/run/pcm32.log 2>&1 &
   cap32=$!
   for try in $($B seq 1 50); do
       [ -S "$root/run/z50-control/pcm31" ] && break
       $B sleep .2
   done
   $B cp /snes25 "$root/opt/z50/snes-probe"
   $B chmod 755 "$root/opt/z50/snes-probe"
   $B cp /test25.sfc "$root/tmp/test25.sfc"
   $B chmod 644 "$root/tmp/test25.sfc"
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/snes-probe /tmp/test25.sfc >/run/test25.log 2>&1 &
   probe=$!
   for try in $($B seq 1 35); do
       $B sleep 1
       if $B grep -q 'SNES ms=.* frames=[1-9].* displayed=[1-9]' /run/test25.log; then
           wnd=$(x search --onlyvisible --name '^Z50 SNES$' | $B head -1)
           if [ -n "$wnd" ]; then
               x getwindowgeometry "$wnd"
               x key --window "$wnd" Escape
               echo SNES-VIDEO-PASS
           fi
           break
       fi
       kill -0 "$probe" 2>/dev/null || break
   done
   $B sleep 2
   $B cat /run/test25.log
   if kill -0 "$probe" 2>/dev/null; then kill "$probe" || true; fi
   wait "$cap32" || true
   $B cat /run/pcm32.log
   echo X11-CHECK-END
   $B poweroff -f
) &
exec /init
'''
extra+=ent('check',init.encode(),0o100755)+ent('TRAILER!!!',b'',0)
Path(kind+'.gz').write_bytes(Path('original/INITRD.GZ' if kind=='v3c' else '../v4z/release/INITRD.GZ').read_bytes()+gzip.compress(extra,1))
if not test and kind!='nosd-z':
 with open(kind+'.gz','ab') as fp:
  fp.write(bytes(-fp.tell()%4))
  for f in ('DESK3D.SFS','MEDIA3D.SFS'):
   fp.write(ent(f,(Path(folder)/f).read_bytes()))
  fp.write(ent('TRAILER!!!',b'',0))
with open(kind+'.log','wb') as log:
 try:
  subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=900)
 except subprocess.TimeoutExpired: print("Timed out")
print(Path(kind+'.log').read_text(errors='replace')[-1900:])
