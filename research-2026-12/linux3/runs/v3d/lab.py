from pathlib import Path
import gzip,subprocess,shutil,sys
root=Path(__file__).resolve().parent
alpine=Path('../../..')/'линукс/buildenv/work/alpine'
qemu=alpine.parents[1]/'z50-go-sdk/qemu/qemu-system-x86_64.exe'
def ent(name,b,mode=0o100644):
 n=name.encode()+b'\0'
 h=b'070701'+b''.join(b'%08X'%v for v in (99999,mode,0,0,1,0,len(b),0,0,0,0,len(n),0))
 return h+n+b'\0'*(-len(h+n)%4)+b+b'\0'*(-len(b)%4)
def run(name,script,disks):
 d=gzip.decompress((alpine/'initramfs-virt').read_bytes())
 d=d[:d.rindex(b'TRAILER!!!')-110]
 d+=ent('pkg',b'',0o40755)
 for f in Path('apks').glob('*.apk'):
  d+=ent('pkg/'+f.name,f.read_bytes())
 init='''#!/bin/busybox sh
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
/bin/busybox --install -s
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
exec </dev/console >/dev/console 2>&1
trap 'sync; poweroff -f' EXIT
set -ex
modprobe virtio_blk
ls /dev/vd*
apk verify /pkg/*.apk
mkdir /lab
for f in /pkg/*.apk; do tar -xzf "$f" -C /lab; done
export PATH=/lab/usr/sbin:/lab/sbin:/lab/usr/bin:/lab/bin:$PATH
export LD_LIBRARY_PATH=/lab/usr/lib:/lab/lib
'''+script+'\necho LAB-PASS\n'
 d+=ent('lab.sh',init.encode(),0o100755)+ent('TRAILER!!!',b'',0)
 Path('lab.gz').write_bytes(gzip.compress(d,1))
 args=[qemu,'-L','.','-accel','tcg,thread=multi','-cpu','max','-m','2800','-smp','3','-kernel','vmlinuz-virt','-initrd','lab.gz','-append','console=ttyS0 quiet panic=1 rdinit=/lab.sh','-display','none','-serial','stdio','-monitor','none','-nic','none','-no-reboot']
 for f,ro in disks:
  args+=['-drive',f'file={f},format=raw,if=virtio,readonly={ro}']
 with open(name+'.log','wb') as out:
  r=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,timeout=800)
 print(Path(name+'.log').read_text(errors='replace')[-1800:])
if __name__=='__main__':
 for x in ('HOME95.IMG','BTSTORE.IMG'): shutil.copyfile('original/Z50LINUX/'+x,x)
 run('check','''e2fsck -fn /dev/vda || echo HOME-STATUS=$?
e2fsck -fn /dev/vdb || echo BT-STATUS=$?
unsquashfs -s /dev/vdc
unsquashfs -s /dev/vdd''',[(f,'on') for f in ('HOME95.IMG','BTSTORE.IMG','original/DESK93.SFS','original/MEDIA93.SFS')])

