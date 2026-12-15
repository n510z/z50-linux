from pathlib import Path
import time
import finish
from guest import run
d=Path(__file__).resolve().parent
for _ in range(180):
    if "VM READY" in (d/"resumeVM.txt").read_text(errors="ignore"): break
    if (d/"resumeVM.err").stat().st_size: raise RuntimeError("see resumeVM.err")
    time.sleep(5)
else: raise TimeoutError()
print(finish.status(),flush=True)
print(run("mountpoint /w && test -f /w/linux3-out/.config && test -s /w/linux3.log && test ! -e /w/linux3.exit && ! pidof make && sha256sum /w/linux3-out/.config /w/linux3-out/drivers/soc/z50_h264_linux3.o"),flush=True)
assert finish.cmd('sha256sum /w/linux3-out/.config').split()[0]=='53ae3f643693acd18e16f25683af2125e9cb5501c35a57f70ffb0b12bb32d4ed'
make="cd /w/r76-src && export ARCH=arm CROSS_COMPILE=arm-none-eabi- KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z && make O=/w/linux3-out -j3 Image >>/w/linux3.log 2>&1 && sha256sum /w/linux3-out/arch/arm/boot/Image >>/w/linux3.log && echo BUILD_OK >>/w/linux3.log; echo $? >/w/linux3.exit; sync"
print(run("setsid sh -c '"+make+"' </dev/null >/tmp/resume.log 2>&1 & echo PID=$!"),flush=True)
while True:
    time.sleep(120)
    try:msg=finish.status()
    except (TimeoutError,ConnectionError):continue
    print(time.strftime('%Y-%m-%d %H:%M:%S'),msg,flush=True)
    if 'EXIT=' in msg:
        assert 'EXIT=0' in msg and 'BUILD_OK' in msg,msg
        break
finish.export()
finish.test()
