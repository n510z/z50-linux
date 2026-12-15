from pathlib import Path
import sys,time
sys.path.insert(0,'tools')
from v4_usb import Board
with Board() as b:
 b.send(Path('initrd-src/surf'),'/run/surf')
 print(b.cmd('sh cp /run/surf /run/z50-x/root/opt/z50/surf; chmod 755 /run/z50-x/root/opt/z50/surf; ls -l /run/z50-x/root/usr/bin/netsurf-gtk'))
 print(b.cmd('user ls -ld /var/cache/fontconfig /lib /usr/lib; xwininfo -root -tree |grep NetSurf |head'))
 print(b.cmd("sh pid=$(pidof jwm); setsid nsenter -t \"$pid\" -m -r -w /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /usr/bin/env HOME=/home/desktop PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000 USER=desktop GDK_BACKEND=x11 NO_AT_BRIDGE=1 JSC_useJIT=false LIBGL_ALWAYS_SOFTWARE=1 GTK_CSD=0 WEBKIT_DISABLE_COMPOSITING_MODE=1 XDG_CACHE_HOME=/run/user/1000/cache /bin/sh /opt/z50/surf https://www.google.com/ >/run/nettest.log 2>&1 </dev/null & echo pid=$!; cat /proc/uptime"))
 for n in range(22):
  time.sleep(1)
  out=b.cmd("user cat /proc/uptime; xwininfo -root -tree|grep -E 'NetSurf|Google'|head -3")
  if 'Google' in out or n%3==0:print(out,flush=True)
  if 'Google' in out:break
 print(b.cmd("sh tail -8 /run/nettest.log"))
