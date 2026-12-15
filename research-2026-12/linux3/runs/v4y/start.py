from pathlib import Path
import sys,time
sys.path.insert(0,'tools')
from v4_usb import Board
p=Path('runs/v4y')
with Board() as b:
 b.check('sh cat /proc/sys/kernel/random/boot_id','ed3d5a5a-c669-4b19-891a-ac266e1d51f9')
 b.check("sh grep 'worker ended' /run/touch.log && ! ps | grep '^ *[0-9]* *0 */init panel-touch' && test ! -e /run/bridge-touch-active && echo FREE","FREE")
 for s,d in [('bridge.py','/run/z50-x/root/tmp/touch-y.py'),('bridge.sh','/run/touch-y.sh')]:
  f=p/s;f.write_bytes(f.read_bytes().replace(b'\r\n',b'\n'));b.send(f,d)
 print(b.cmd('sh setsid /bin/busybox sh /run/touch-y.sh </dev/null >/run/touch-y.log 2>&1 &'))
 time.sleep(2)
 print(b.cmd("sh cat /run/touch-y.log; ps |grep -E 'panel-touch|touch-y'|grep -v grep|cut -c1-125"))
