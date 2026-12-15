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
Path("uImage-color").write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
args=[qemu.with_name('qemu-system-arm.exe'),'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1450','-kernel','uImage-color','-initrd',kind+'.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1 z50.testcpus=2','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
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
 for i,f in enumerate(['DESK3D.SFS','MEDIA3D.SFS']):
  args+=['-drive',f'if=none,id=d{i},format=raw,readonly=on,file=E:/{f}','-device',f'virtio-blk-device,drive=d{i}']
  init+=f'''for d in /sys/block/vd*; do
    if [ "$($B cat $d/size)" = "{(Path('E:/')/f).stat().st_size//512}" ]; then
        $B dd if=/dev/$($B basename "$d") of=/run/z50-log/{f} bs=1M
    fi
done
'''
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
   $B touch "$root/tmp/test.mov"
   $B mount -o bind /color.mov "$root/tmp/test.mov"
   movie() { $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/movie -file /tmp/test.mov -frames 4 "$@"; }
   movie -movie -probe || echo PROBE-FAIL
   if movie -color > /run/color.raw; then
       $B wc -c < /run/color.raw
       $B sha256sum /run/color.raw
       for i in 0 1 2 3; do
          $B dd if=/run/color.raw bs=1163528 skip=$i count=1 2>/dev/null > /run/f
          $B od -An -tu4 -N8 /run/f
          $B tail -c +9 /run/f | $B sha256sum
       done
       if [ "$($B wc -c < /run/color.raw)" = 4654112 ]; then echo COLOR-PASS; fi
   else echo COLOR-FAIL; fi
   echo X11-CHECK-END
   $B poweroff -f
) &
exec /init
'''
extra+=ent('check',init.encode(),0o100755)+ent('TRAILER!!!',b'',0)
Path(kind+'.gz').write_bytes(Path('original/INITRD.GZ' if kind=='v3c' else 'release/INITRD.GZ').read_bytes()+gzip.compress(extra,1))
with open(kind+'.log','wb') as log:
 try:
  subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=660)
 except subprocess.TimeoutExpired: print("Timed out")
print(Path(kind+'.log').read_text(errors='replace')[-1900:])
