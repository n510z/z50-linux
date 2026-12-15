from pathlib import Path
import sys,subprocess,time,shutil
from concurrent.futures import ThreadPoolExecutor,wait
d=Path(__file__).parent
r=Path('Z:/proshivka/линукс')
out=r/'out/h264-linux-drain8'
image=d/'drain-Image.bin'
zimage=d/'drain-zImage.bin'
deadline=time.monotonic()+720
while time.monotonic()<deadline:
    if zimage.exists() and image.exists() and zimage.stat().st_size>1000000:
        time.sleep(2)
        break
    time.sleep(3)
else: raise SystemExit('build timed out')
if b'output drain' not in image.read_bytes():
    raise SystemExit('unexpected uncompressed kernel')
def call(script,*args):
    subprocess.run([sys.executable,'-u','-B',str(r/script),*map(str,args)],check=True)
with ThreadPoolExecutor(2) as pool:
    futures=[pool.submit(call,'kernel/test_h264_pool_arm.py',zimage),pool.submit(call,'kernel/build_h264_memory_probe.py',r/'out/linux-r102',out,'--linux-image',image)]
    for f in futures:f.result()
if 'Z50_SEQUENCE_IDLE_PASS' not in (d/'qemu-pool-test.log').read_text(): raise RuntimeError('missing eight-frame sysfs test')
shutil.copy2(d/'qemu-pool-test.log',out/'qemu-pool-test.log')
shutil.copy2(zimage,out/'qemu-zImage.bin')
call('bt_console.py','install',out)
