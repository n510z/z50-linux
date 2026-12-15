from pathlib import Path
import subprocess, sys, os
d=Path(__file__).parent
s=(d/'pd_build_complete.py').read_text(encoding='utf-8-sig')
start=s.index('log=d/')
stop=s.index('for name,data in src.items():')
(d/'drain_setup.py').write_text('import socket,time\nfrom pathlib import Path\nfrom guest import run\nd=Path(__file__).parent\n'+s[start:stop].replace('pd-final-serial.log','drain1-serial.log'),encoding='utf-8')
(d/'drain_build.py').write_text(s[:start]+s[s.index('def cmd('):s.index("cmd('mount --make-rprivate")]+s[stop:s.index("for name in ('Image','zImage'):")],encoding='utf-8')
(d/'drain_export.py').write_text((d/'pd_export.py').read_text().replace('work_banks=2x12MiB','first-frame').replace('completed-','drain-'),encoding='utf-8')
q=Path('линукс/buildenv/z50-go-sdk/qemu/qemu-system-x86_64.exe').resolve()
a=Path('C:/tmp/z50-r76-build/alpine')
repo='https://dl-cdn.alpinelinux.org/alpine/v3.24'
args=[str(q),'-L','C:/tmp/z50-r76-build/qemu-roms','-accel','tcg,thread=multi','-cpu','max','-smp','3','-m','4096','-kernel',str(a/'vmlinuz-virt'),'-initrd',str(a/'initramfs-virt'),'-append',f'noapic console=ttyS0 ip=dhcp alpine_repo={repo}/main modloop={repo}/releases/x86_64/netboot/modloop-virt','-drive',f'file={d}/pd-build.qcow2,if=virtio,format=qcow2','-nic','user,model=virtio-net-pci','-display','none','-chardev',f'socket,id=ser,host=127.0.0.1,port=4655,server=on,wait=off,logfile={d}/drain1-serial.log','-serial','chardev:ser','-qmp','tcp:127.0.0.1:4656,server=on,wait=off','-monitor','none']
with (d/'drain1-vm.log').open('wb') as log:
 p=subprocess.Popen(args,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
 try:
  subprocess.run([sys.executable,'-u',str(d/'drain_setup.py')],check=True)
  print('BUILD ENVIRONMENT READY',flush=True)
  p.wait()
 except:
  p.terminate()
  raise

