"""Synthetic iNES, LoROM and MOV on the actual ARM desktop. No card or ROM required."""
from pathlib import Path
import re, sys, tempfile, subprocess, struct
from retro_qemu import prepare,boot,R
from audio31.tone32 import tone

def nrom():
    code=bytearray.fromhex('78 d8 a2 ff 9a a9 00 8d 00 20 8d 01 20')
    blank=bytes.fromhex('2c 02 20 10 fb')
    code+=blank*2
    def reg(addr,value):
        code.extend(struct.pack('<BBBH',0xa9,value,0x8d,addr))
    for addr,val in [(0x4017,64),(0x4015,1),(0x4000,0xbf),(0x4001,8),(0x4002,0xfd),(0x4003,8)]:
        reg(addr,val)
    loop=0x8000+len(code)
    code+=blank
    reg(0x2006,0x3f)
    reg(0x2006,0)
    code+=bytes.fromhex('e8 8a 29 0f 09 10 8d 07 20')
    reg(0x2006,0)
    reg(0x2006,0)
    reg(0x2001,0x1e)
    code+=struct.pack('<BH',0x4c,loop)
    return b'NES\x1a'+bytes([1,1])+bytes(10)+code.ljust(16378,b'\xea')+b'\x00\x80'*3+bytes(8192)

def snes_ntsc():
    # Reuse the SPC tone and replace its idle loop. Stream a new backdrop
    # colour into CGRAM on each rising edge of VBlank, with display enabled.
    rom=bytearray(tone())
    rom[0x7fd9]=1
    pos=rom.index(b'\x80\xfe'+b'\xea'*8)
    code=bytes.fromhex('a9 0f 8d 00 21 a2 00')
    code+=bytes.fromhex('ad 12 42 30 fb ad 12 42 10 fb')
    code+=bytes.fromhex('a9 00 8d 21 21 e8 8a 8d 22 21 8a 29 7f 8d 22 21')
    code+=struct.pack('<BH',0x4c,0x8007+pos)
    rom[pos:pos+len(code)]=code
    return bytes(rom)

def mov():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'tone.mov'
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=s=320x240:r=30:d=4',
                        '-f','lavfi','-i','sine=frequency=660:sample_rate=48000:duration=4',
                        '-c:v','libx264','-preset','ultrafast','-c:a','pcm_s16le','-ac','2',str(p)],check=True)
        return p.read_bytes()
ntsc='--ntsc' in sys.argv[2:]
release=Path(sys.argv[1]).resolve()
root,files=prepare(release,R.anchor)
init='''#!/bin/busybox sh
set -e
B=/bin/busybox
$B mount -t devtmpfs devtmpfs /dev
$B mount -t proc proc /proc
$B mount -t sysfs sysfs /sys
$B mkdir -p /tmp /run/z50-log/Z50LINUX /run/z50-log/RETRO /run/z50-log/ROMS/NES /run/z50-log/ROMS/SNES
$B ip link set lo up
$B mv /home.img /run/z50-log/Z50LINUX/HOME95.IMG
$B mv /PLAYER.TGZ /run/z50-log/RETRO/
$B mv /probe.nes /run/z50-log/ROMS/NES/
$B mv /probe.sfc /run/z50-log/ROMS/SNES/
$B mv /probe.mov /run/z50-log/ROMS/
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
   user() { $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups "$@"; }
   listen() {
       echo BEGIN-$1
       $B chroot "$root" /usr/bin/python3 -B -u /tmp/sink.py "$1" >/run/sink.log 2>&1 &
       sink=$!
       for t in $($B seq 1 40); do $B grep -q READY /run/sink.log && break; $B sleep .25; done
   }
   finish() {
       $B sleep 1
       $B cat /run/sink.log
       kill "$sink" 2>/dev/null || true
       wait "$sink" 2>/dev/null || true
   }
   listen MOV
   user /opt/z50/media /media/Card/ROMS/probe.mov >/run/movie.log 2>&1 &
   movie=$!
   $B sleep 7
   x getwindowfocus getwindowname || true
   x key Escape
   finish
   $B cat /run/movie.log
   user /opt/z50/retro >/run/menu.log 2>&1 &
   menu=$!
   for t in $($B seq 1 25); do
       win=$(x search --onlyvisible --name '^Z50 Retro$' | $B head -1)
       [ -n "$win" ] && break
       $B sleep .5
   done
   [ -n "$win" ] || { $B cat /run/menu.log; $B poweroff -f; exit 1; }
   for game in NES SNES CLASSIC; do
       listen "$game"
       x windowactivate "$win"
       col=110
       if [ "$game" = SNES ]; then col=510; fi
       x mousemove --window "$win" "$col" 24 click 1
       $B sleep .4
       if [ "$game" = CLASSIC ]; then x mousemove --window "$win" 108 72 click 1; $B sleep .4; fi
       x key Return
       $B sleep 6
       x getwindowfocus getwindowname || true
       echo MODE=$($B od -An -N1 -tu1 "$rt/retro-mode" | $B tr -d ' ')
       if [ "$game" != CLASSIC ]; then
           x keydown Right; $B sleep .4; x keyup Right; x key z
           $B sleep 11
       fi
       x key Escape
       $B sleep 1
       $B cat "$rt/retro.log" || true
       finish
   done
   x key Escape
   $B cat /run/menu.log
   echo RETRO-END
   $B poweroff -f
) &
exec /init
'''
sink=r"""import socket,os,array,threading,time,sys
tag=sys.argv[1]
def listener(name,kind):
    p='/run/z50-control/'+name
    if os.path.exists(p):os.unlink(p)
    s=socket.socket(socket.AF_UNIX,kind)
    s.bind(p)
    os.chown(p,0,1000)
    os.chmod(p,0o660)
    if kind!=socket.SOCK_DGRAM:s.listen(1)
    return s
def clock(s):
    c,_=s.accept()
    with c:
        req=c.recv(2048)
        print('MOV-REQUEST',req)
        assert req.startswith(b'0 /media/Card/ROMS/probe.mov')
        c.sendall(b'TOTAL 4000 0\nFPS 30\n')
        start=time.monotonic()
        for ms in range(0,4000,200):
            c.sendall(('POS %d\n'%ms).encode())
            time.sleep(max(0,start+(ms+200)/1000-time.monotonic()))
        c.sendall(b'END\n')
        time.sleep(.3)
def lcd(s):
    prev=None
    changed=count=0
    while True:
        b=s.recv(122881)
        assert len(b)==122880
        changed+=prev!=b
        count+=1
        prev=b
        if count==1 or count%100==0:print(tag,'LCD packets=%d changed=%d'%(count,changed))
if tag=='MOV':
    threading.Thread(target=clock,args=(listener('movie',socket.SOCK_STREAM),),daemon=True).start()
else:
    threading.Thread(target=lcd,args=(listener('snes27',socket.SOCK_DGRAM),),daemon=True).start()
with listener('pcm31',socket.SOCK_SEQPACKET) as s:
    print('READY')
    c,_=s.accept()
    samples=active=0
    start=time.monotonic()
    while data:=c.recv(1026):
        assert len(data)<=1024 and len(data)%2==0
        a=array.array('h',data)
        samples+=len(a)
        active+=len(a)-a.count(0)
        if tag=='MOV':time.sleep(max(0,start+samples/16000-time.monotonic()))
    print(tag,'PCM samples=%d active=%d'%(samples,active))
"""
out=boot(root,files,release,init,sink,[('probe.mov',mov()),('probe.nes',nrom()),('probe.sfc',snes_ntsc() if ntsc else tone())],'-ntsc' if ntsc else '-audio')
print(out[-5200:])
assert 'RETRO-END' in out and 'MOV-REQUEST' in out
for tag in ('MOV','NES','SNES'):
    section=out.split('BEGIN-'+tag)[1].split('BEGIN-')[0]
    samples,active=map(int,re.search(tag+r' PCM samples=(\d+) active=(\d+)',section).groups())
    assert active>10000 and samples>40000
    if tag=='MOV':
        assert 60000<=samples<=68000
        continue
    assert 'MODE=4' in section and 'LCD packets=1' in section
    assert 'dropped=0' in section and not re.search(r'dropped=[1-9]',section)
    if tag=='NES' or ntsc:
        assert int(re.search('LCD packets=100 changed=([0-9]+)',section)[1])>30
        assert 'target=60' in section
    else:
        assert 'target=50' in section
    periods=re.findall(tag+r' ms=(\d+) frames=(\d+) displayed=(\d+) target=(\d+) direct=(\d+) busy=(\d+) late=(\d+)',section)
    assert len(periods)>=2
    ms,frames,shown,_,direct,busy,late=map(sum,zip(*[list(map(int,row)) for row in periods]))
    print(f'{tag}-QEMU {frames=} {ms=} fps={frames*1000/ms:.2f} {direct=} {late=} {busy=}')
assert 'Using module: nes' in out.split('BEGIN-CLASSIC')[1]
print('RETRO3-AUDIO-PASS')
