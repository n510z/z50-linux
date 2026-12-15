"""Print kernel-relative Z50 boot times from a saved, single-boot dmesg or COM3."""
from pathlib import Path
import re,sys
def report(log):
    t={}
    for line in log.splitlines():
        m=re.match(r'^\[\s*(\d+\.\d+)\]\s+(.*)$',line)
        if not m:continue
        when=float(m[1]); msg=m[2]
        if 'Run /init as init process' in msg:key='/init'
        elif 'mmc0: error ' in msg:key='mmc0.error'
        elif 'mmc0: new ' in msg:key='mmc0.new'
        elif 'stage=' in msg:
            key=msg.split('stage=',1)[1].split()[0]
            if key=='display.first-frame' and 'desktop-splash' in msg:key='splash'
        else:continue
        t.setdefault(key,when)
    for k in ('mmc0.error','mmc0.new','/init','sd.device-timeout','sd.journal-attached','splash','desktop.mount-ready','desktop.x-input-open','desktop.x11-ready','display.x11-frame','desktop.failed','display.first-frame'):
        if k in t:print(f'{k:26} {t[k]:8.3f} s')
    for a,b in [('/init','desktop.mount-ready'),('desktop.mount-ready','desktop.x-input-open'),('desktop.x-input-open','desktop.x11-ready'),('desktop.x11-ready','display.x11-frame'),('mmc0.error','desktop.failed')]:
        if a in t and b in t:print(f'{a} -> {b}  {t[b]-t[a]:.3f} s')
    if 'display.x11-frame' in t:print(f'v3d minus this boot  {56.198-t["display.x11-frame"]:+.3f} s')
if __name__=='__main__':
    if len(sys.argv)>1:
        report(Path(sys.argv[1]).read_text(encoding='utf8',errors='replace'))
    else:
        from v4_usb import Board
        with Board() as b:
            log=b.cmd('sh cat /proc/sys/kernel/random/boot_id; cat /proc/uptime; cat /proc/cmdline; dmesg | grep -Ei "stage=|mmc0|mmcblk0|Run /init|I/O error|SDHCI|crc error"; cat /proc/partitions',45)
        print(log)
        report(log)
