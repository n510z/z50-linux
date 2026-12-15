"""One 11-second sample on a fresh boot only. No retries, no watchdog kills."""
import sys,hashlib,time
from pathlib import Path
sys.path.insert(0,'tools')
from v4_usb import Board
p=Path(__file__).resolve().parent
with Board() as b:
    pre=b.cmd("sh cat /proc/sys/kernel/random/boot_id; cat /proc/uptime; dmesg | grep -E 'stage=(init.version|display.x11-frame|loader.timers|display.first-frame|movie[.])|codec close'; grep z50-h264 /proc/interrupts")
    print(pre,flush=True)
    boot=pre.splitlines()[0].strip()
    assert len(boot)==36 and boot!='cce68867-cb01-4acf-a4db-3f4cce83471e'
    assert 'init.version v4y' in pre and 'display.x11-frame' in pre and 'stage=movie.' not in pre and 'codec close' not in pre
    irq=next(line for line in pre.splitlines() if 'z50-h264' in line)
    assert all(n=='0' for n in irq.split()[1:3])
    p=p/boot
    p.mkdir(exist_ok=True)
    (p/'pre.txt').write_text(pre)
    b.check("sha256 /etc/z50-desktop/movie",hashlib.sha256((p.parent.parent/'movie').read_bytes()).hexdigest(),45)
    b.check("sh ! pidof movie && ! pidof media && test ! -e /run/cold3.log && test $(stat -c %s /run/z50-log/DCIM/100NZ_50/DSC_0003.MOV) = 1182133348 && echo READY","READY")
    print(b.cmd("sh setsid /etc/z50-desktop/movie -movie -show -frames 330 -file /run/z50-log/DCIM/100NZ_50/DSC_0003.MOV </dev/null >/run/cold3.log 2>&1 & echo COLD3=$!"),flush=True)
    for i in range(28):
        time.sleep(2)
        tail=b.cmd("sh tail -5 /run/cold3.log; pidof movie || echo EXITED")
        print(tail,flush=True)
        if 'EXITED' in tail:break
    s=b.cmd("sh cat /run/cold3.log; grep z50-h264 /proc/interrupts; dmesg | grep 'codec close' | tail -6; tail -3 /run/touch.log")
    (p/'result.txt').write_text(s)
    print('\n'.join(x for x in s.splitlines() if not x.startswith(('POS ','  frame '))),flush=True)
