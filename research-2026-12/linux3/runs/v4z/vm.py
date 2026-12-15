from pathlib import Path
import subprocess,sys
d=Path(__file__).parent
q=next(Path.cwd().parent.glob('*/buildenv/z50-go-sdk/qemu/qemu-system-x86_64.exe')).resolve()
a=Path('C:/tmp/z50-r76-build/alpine')
repo='https://dl-cdn.alpinelinux.org/alpine/v3.24'
args=[str(q),'-L','C:/tmp/z50-r76-build/qemu-roms','-accel','tcg,thread=multi','-cpu','max','-smp','3','-m','4096','-kernel',str(a/'vmlinuz-virt'),'-initrd',str(a/'initramfs-virt'),'-append',f'noapic console=ttyS0 ip=dhcp alpine_repo={repo}/main modloop={repo}/releases/x86_64/netboot/modloop-virt','-drive',f'file={d}/kernel.qcow2,if=virtio,format=qcow2,cache=writeback','-nic','user,model=virtio-net-pci','-display','none','-chardev',f'socket,id=ser,host=127.0.0.1,port=4755,server=on,wait=off,logfile={d}/vm-serial.log','-serial','chardev:ser','-qmp','tcp:127.0.0.1:4756,server=on,wait=off','-monitor','none']

import os,time
os.environ['TMP']=os.environ['TEMP']=str(d)
if not (d/'kernel.qcow2').exists():
 subprocess.run([str(q.with_name('qemu-img.exe')),'create','-f','qcow2','-F','qcow2','-b','C:/tmp/z50-h264-build/pd-build.qcow2',str(d/'kernel.qcow2')],check=True)
with (d/'vm.out').open('wb') as log:
 p=subprocess.Popen(args,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
 try:
  time.sleep(1)
  if p.poll() is not None:raise RuntimeError((d/'vm.out').read_bytes())
  subprocess.run([sys.executable,'-B','-u',str(d/'setup.py')],check=True)
  print('VM READY',flush=True)
  p.wait()
 finally:
  if p.poll() is None: p.terminate();p.wait()
