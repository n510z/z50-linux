from pathlib import Path
import os,sys,subprocess,io,struct,gzip,zlib
from FATtools import mkfat
# Run with python -B -X utf8=0 on this Windows host (FATtools encoding table).
here=Path(__file__).resolve().parent
kit=here.parents[2]/'linux4'
sys.path.insert(0,str(kit/'runs/v3d'))
from lab import ent,qemu
os.chdir(here)
rel=kit/'output/20261214-033503'
kernel=(rel/'ZIMAGE').read_bytes()
head=struct.pack(">7I4B32s",0x27051956,0,0,len(kernel),0x40008000,0x40008000,zlib.crc32(kernel),5,2,2,0,b"Z50")
Path("uImage26").write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
args=[qemu,'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1152','-kernel','uImage26','-initrd','storage26.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1 z50.testcpus=2','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
disk=io.BytesIO(bytes(128<<20))
assert mkfat.exfat_mkfs(disk,128<<20)==0
sh="""#!/bin/busybox sh
set -ex
B=/bin/busybox
$B mount -t devtmpfs devtmpfs /dev
$B mount -t proc proc /proc
$B mount -t sysfs sysfs /sys
$B mkdir -p /card /home26 /bt26
$B mount -t exfat -o loop,rw,nosuid,nodev,noexec /sd26.img /card
$B cp /store.img /card/HOME95.IMG
$B cp /store.img /card/BTSTORE.IMG
$B mount -t ext4 -o loop,rw,noatime,sync,nosuid,nodev,noexec /card/HOME95.IMG /home26
$B mount -t ext4 -o loop,rw,sync,nosuid,nodev,noexec /card/BTSTORE.IMG /bt26
echo marker > /home26/.settings
echo marker > /bt26/.pair
exec 7>/card/POWER.LOG
echo start >&7
$B sync
$B cat /proc/mounts
$B umount /bt26
$B umount /home26
dev=$($B awk '$2=="/card"{print $1}' /proc/mounts)
if $B mount -t exfat -o remount,ro,nodev,nosuid,noexec "$dev" /card; then echo WRITER-UNEXPECTED;exit 1; fi
echo close >&7
exec 7>&-
$B sync
$B sleep .4
$B mount -t exfat -o remount,ro,nodev,nosuid,noexec "$dev" /card
$B grep ' /card exfat ro,' /proc/mounts
$B mount -t ext4 -o loop,ro /card/HOME95.IMG /home26
$B grep marker /home26/.settings
$B mount -t ext4 -o loop,ro /card/BTSTORE.IMG /bt26
$B grep marker /bt26/.pair
echo STORAGE-26-PASS
$B poweroff -f
"""
extra=ent('check',sh.encode(),0o100755)+ent('sd26.img',disk.getvalue())+ent('store.img',(kit/'runs/v3d/HOME95.IMG').read_bytes())+ent('TRAILER!!!',b'',0)
Path('storage26.gz').write_bytes((rel/'INITRD.GZ').read_bytes()+gzip.compress(extra,1))
with open('storage26.log','wb') as out:subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,timeout=180)
s=Path('storage26.log').read_text(errors='replace')
print(s[-650:])
assert 'STORAGE-26-PASS' in s
