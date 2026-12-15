from pathlib import Path
import sys
sys.path.insert(0,'../v3d')
from lab import ent, qemu
import subprocess,sys,gzip
kind=sys.argv[1]
test=kind.startswith('tests')
import zlib,struct
kernel=Path("../v4x/release/ZIMAGE").read_bytes()
head=struct.pack(">7I4B32s",0x27051956,0,0,len(kernel),0x40008000,0x40008000,zlib.crc32(kernel),5,2,2,0,b"Z50")
Path("uImage").write_bytes(head[:4]+struct.pack(">I",zlib.crc32(head))+head[8:]+kernel)
args=[qemu.with_name('qemu-system-arm.exe'),'-L','.', '-M','virt,highmem=off','-cpu','cortex-a7,neon=off,vfp-d32=off,vfp=off','-smp','2','-m','1450','-kernel','uImage','-initrd',kind+'.gz','-append','console=ttyAMA0 loglevel=3 rdinit=/check panic=1 z50.testcpus=2','-display','none','-nic','none','-serial','stdio','-monitor','none','-no-reboot']
args+=['-accel','tcg,thread=single']
with open('click-retry-x.log','wb') as log:
 subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=720,check=True)
log=Path('click-retry-x.log').read_text(errors='replace')
assert all(t in log for t in ['stage=apps.tools','stage=init.version v4x','stage=desktop.x11-ready','MATRIX flat16','X11-CHECK-END','KEYS-PASS','SPEED-PASS','READER-PASS','203fef4934c30d5dd63ff351c54cd24077a4e11dc4a31578f3e4a4ea75347fc5  /run/color.raw'])
assert log.count('CLOSE-PASS')==2 and 'panic:' not in log and 'CLOSE-FAIL' not in log
print('PASS click-x')