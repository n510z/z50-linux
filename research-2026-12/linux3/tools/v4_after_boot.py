"""Collect non-identifying boot and performance diagnostics over COM3."""
from v4_usb import Board
import time
with Board() as b:
    def run(c):
        print(c,flush=True)
        out=b.cmd(c,45)
        print(out,flush=True)
        return out
    run('sh uptime; cat /proc/cmdline; dmesg | grep -Ei "z50.led-|mmc0|sdhci|sd: |sdxc|tuning|crc error|I/O error|stage=(init|uhs|desktop|display|v4)" | tail -65')
    run('peek 0x2a10003c 2')
    run('peek 0x2a100114 1')
    run('peek 0x2a100220 1')
    run('sh cat /run/exmcu.stats; cat /proc/mounts | grep -E " /run/z50-log | /run/z50-x/root/home/desktop "')
    if 'MOUNTED' in b.cmd('sh test -e /run/z50-log/DESK3D.SFS && echo MOUNTED'):
        run('perf sd')
        run('perf sd')
    run("sh p=$(ps | awk '/[e]xe exmcu-rx/{print $1;exit}'); cat /proc/uptime; head -1 /proc/stat; cat /proc/$p/stat; sleep 5; cat /proc/uptime; head -1 /proc/stat; cat /proc/$p/stat; cat /run/exmcu.stats")
    if 'READY' in b.cmd('sh test -e /run/z50-x/root/run/user/1000/wm-ready && echo READY'):
        for name in ('settings','files'):
            run(f'user read t rest < /proc/uptime; echo start=$t; /opt/z50/quick {name} --probe; echo status=$?')
        run('sh ps | grep -E "/opt/z50/(input|quick)" | grep -v grep; cat /run/exmcu.stats')
