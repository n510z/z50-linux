"""Run a user-provided Mega Drive cartridge in a disposable ARM desktop."""
from retro_qemu import prepare,boot,R
from pathlib import Path
import sys, re, io, tarfile
rompath=Path(sys.argv[1]).resolve()
rom=rompath.read_bytes()
assert len(rom)<=8<<20 and rom[0x100:0x104]==b'SEGA'
release=Path(sys.argv[2]) if len(sys.argv)>2 else R/'release/Z50-33B2-from-33B.zip'
root,files=prepare(release,rompath.anchor)
init='''#!/bin/busybox sh
set -e
B=/bin/busybox
$B mount -t devtmpfs devtmpfs /dev
$B mount -t proc proc /proc
$B mount -t sysfs sysfs /sys
$B mkdir -p /tmp /run/z50-log/Z50LINUX /run/z50-log/RETRO /run/z50-log/ROMS/SEGA
$B ip link set lo up
$B mv /home.img /run/z50-log/Z50LINUX/HOME95.IMG
$B mv /PLAYER.TGZ /run/z50-log/RETRO/
$B mv /probe.md /run/z50-log/ROMS/SEGA/
$B mv /APPS4Z.BIN /SURF4V.TGZ /WIFI4V.BIN.test /DESK3D.SFS /MEDIA3D.SFS /run/z50-log/
$B mv /run/z50-log/WIFI4V.BIN.test /run/z50-log/WIFI4V.BIN
export TEST_WIFI_PACKAGE=1
(
   root=/run/z50-x/root
   rt=$root/run/user/1000
   until [ -e "$rt/input-ready" ] && [ -e "$rt/wm-ready" ]; do $B sleep 1; done
   export DISPLAY=:0 HOME=/home/desktop XDG_RUNTIME_DIR=/run/user/1000
   x() { $B chroot "$root" /usr/bin/xdotool "$@"; }
   $B ls -l "$root/media/Card/" "$root/run/z50-control/" || true
   $B cp /sink.py "$root/tmp/sink.py"
   $B chroot "$root" /usr/bin/python3 -B /tmp/sink.py >/run/sink.log 2>&1 &
   for t in $($B seq 1 40); do [ -S "$root/run/z50-control/pcm31" ] && break; $B sleep .25; done
   echo SEGA-START
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /bin/sh /opt/z50/play.sh SEGA /media/Card/ROMS/SEGA/probe.md fast >/run/probe.log 2>&1 &
   pid=$!
   for t in $($B seq 1 24); do
       $B sleep 2
       kill -0 $pid 2>/dev/null || break
       echo tick=$t; $B tail -3 /run/probe.log
       $B awk '{print $1,$2,$3,$14,$15}' /proc/$pid/stat || true
       $B od -An -N4 -tu4 "$rt/damage" || true
       if [ "$t" = 4 ] || [ "$t" = 10 ]; then
           x getwindowfocus getwindowname || true
           x keydown Return; $B sleep .35; x keyup Return
       fi
       if [ "$t" = 13 ]; then x keydown Right; fi
       if [ "$t" = 17 ]; then x keydown z; $B sleep .35; x keyup z; fi
       if [ "$t" = 20 ]; then x keyup Right; fi
       if [ "$t" = 23 ]; then x key Escape; fi
   done
   kill $pid 2>/dev/null || true
   wait $pid && echo GAME-EXIT-OK || echo GAME-EXIT-$?
   $B sleep 1
   $B cat /run/probe.log /run/sink.log
   echo SEGA-END
   $B poweroff -f
) &
exec /init
'''
menu='''   echo SEGA-MENU
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/retro >/run/menu.log 2>&1 &
   menu=$!
   for t in $($B seq 1 25); do
       win=$(x search --onlyvisible --name '^Z50 Retro$' | $B head -1)
       [ -n "$win" ] && break
       $B sleep .5
   done
   [ -n "$win" ] || { $B cat /run/menu.log; $B poweroff -f; exit 1; }
   x windowactivate "$win"
   $B sleep 1
   x mousemove --window "$win" 313 24 click 1
   $B sleep .5
   x key Return
   for t in $($B seq 1 40); do
       wnd=$(x search --onlyvisible --name '^Z50 Mega Drive$' | $B head -1)
       [ -n "$wnd" ] && break
       $B sleep .5
   done
   if [ -n "$wnd" ]; then
       x getwindowgeometry "$wnd"
       $B sleep 7
       echo MODE=$($B od -An -N1 -tu1 "$rt/retro-mode" | $B tr -d ' ')
       x keydown Return; $B sleep .1; x keyup Return
       $B sleep 5
       if $B grep -q 'stage=v4.md.roll ' "$rt/retro.log"; then
           x key w
           $B sleep 1
           x key q
           $B sleep 1
           x key s
           $B sleep 1
           x key Tab
           $B sleep .5
       fi
       x keydown Right
       for t in 1 2 3 4; do
           $B sleep 3
           x keydown z; $B sleep .18; x keyup z
           $B tail -3 "$rt/retro.log"
       done
       x keyup Right
       $B sleep 3
       x key Escape
       $B sleep 2
       echo MEASURED
       $B cat "$rt/retro.log" /run/sink.log
       x windowactivate "$win"
       x mousemove --window "$win" 109 72 click 1
       $B sleep .4
       x key Return
       for i in $($B seq 1 30); do
           $B sleep .5
           if $B grep -q 'Using module:' "$rt/retro.log" && [ "$(x getwindowfocus getwindowname)" = probe ]; then break; fi
       done
       $B sleep 2
       x getwindowfocus getwindowname || true
       x key Escape
       for i in $($B seq 1 20); do
           $B sleep .5
           [ "$(x getwindowfocus getwindowname)" = "Z50 Retro" ] && break
           if [ "$i" = 8 ]; then x key Escape; fi
       done
       $B grep 'Using module:' "$rt/retro.log" && echo CLASSIC-OK || true
       x key Escape
       $B sleep 1
   else
       $B cat "$rt/retro.log" || true
   fi
   $B cat /run/menu.log
   kill "$menu" 2>/dev/null || true
   echo SEGA-END
   $B poweroff -f
'''
with tarfile.open(fileobj=io.BytesIO(files['RETRO/PLAYER.TGZ'])) as tar:
    candidate='md' in tar.getnames()
if candidate:
    init=init[:init.index('   echo SEGA-START')]+menu+init[init.index(') &\nexec /init'):]
sink="""import socket,os,array,threading,time
def lcd():
    p='/run/z50-control/snes27'
    s=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
    s.bind(p)
    os.chown(p,0,1000)
    os.chmod(p,0o660)
    prev=None
    changed=count=0
    start=time.monotonic()
    while True:
        b=s.recv(122881)
        assert len(b)==122880
        changed+=prev!=b
        count+=1
        prev=b
        if count%100==0:print('LCD packets=%d changed=%d time=%.3f'%(count,changed,time.monotonic()-start),flush=True)
threading.Thread(target=lcd,daemon=True).start()
p='/run/z50-control/pcm31'
with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as s:
    s.bind(p)
    os.chown(p,0,1000)
    os.chmod(p,0o660)
    s.listen(1)
    c,_=s.accept()
    samples=active=0
    while data:=c.recv(1026):
        assert len(data)<=1024 and len(data)%2==0
        a=array.array('h',data)
        samples+=len(a)
        active+=len(a)-a.count(0)
    print('PCM samples=%d active=%d'%(samples,active))
"""
out=boot(root,files,release,init,sink,[('probe.md',rom)])
print(out[-4200:])
assert 'SEGA-END' in out
if candidate:
    assert 'MODE=4' in out and 'CLASSIC-OK' in out and out.count('stage=v4.retro.return')>=2
    samples,active=map(int,re.search(r'PCM samples=(\d+) active=(\d+)',out).groups())
    assert active>1000 and samples>100000
    assert int(re.search(r'MD input=([0-9a-f]+)',out)[1],16)&0x98==0x98
    if 'SEGA2-' in release.name or 'RETRO3-' in release.name:
        assert 'stage=v4.md.roll ' in out
        match=re.search(r'MD input=([0-9a-f]+) raw=([0-9a-f]+) rolls=(\d+) down=(\d+)',out)
        assert match and int(match[1],16)&0xde==0xde and int(match[2],16)&0xf00==0xf00
        assert int(match[3])>=2 and int(match[4])>=16
        print('MD-ROLL-PASS',match[0])
    assert 'LCD packets=100' in out
    measured=out.split('MEASURED')[-1]
    periods=re.findall(r'MD ms=(\d+) frames=(\d+) displayed=(\d+) target=(\d+) direct=(\d+) busy=(\d+) late=(\d+)',measured)
    assert len(periods)>=4
    ms,frames,shown,_,direct,busy,late=map(sum,zip(*[list(map(int,row)) for row in periods]))
    print(f'MD-QEMU-PASS {frames=} {ms=} fps={frames*1000/ms:.2f} {direct=} {late=} {busy=}')
else:
    assert 'GAME-EXIT-OK' in out and 'Using module: md' in out
