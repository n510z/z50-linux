"""Local synthetic CPU loops only, no game files or firmware. Never install."""
from config import options
from pathlib import Path
import struct,shlex
out=Path(__file__).resolve().parents[2]/'runs/retro1/testfiles'
out.mkdir(exist_ok=True)
nes=bytearray(b'NES\x1a\1\1'+bytes(10+16384+8192))
nes[16:20]=bytes.fromhex('78 4c 01 80')
nes[16+16384-6:16+16384]=struct.pack('<3H',*[0x8000]*3)
(out/'dummy.nes').write_bytes(nes)
md=bytearray(131072)
md[:8]=struct.pack('>II',0xfffe00,0x200)
md[0x100:0x200]=b' '*256
md[256:272]=b'SEGA MEGA DRIVE '
md[0x1a0:0x1b0]=struct.pack('>IIII',0,len(md)-1,0xff0000,0xffffff)
md[0x1f0:0x1f3]=b'JUE'
md[512:514]=md[398:400]=bytes.fromhex('60fe')
(out/'dummy.md').write_bytes(md)
sn=bytearray(65536)
sn[:3]=bytes.fromhex('78 80 fe')
sn[0x7fc0:0x7fd5]=b'Z50 TEST'.ljust(21)
sn[0x7fd5:0x7fdc]=bytes([32,0,6,0,1,0,0])
sn[0x7ffc:0x7ffe]=bytes.fromhex('00 80')
c=(sum(sn)+510)&65535
sn[0x7fdc:0x7fe0]=struct.pack('<HH',c^65535,c)
(out/'dummy.sfc').write_bytes(sn)
s=''
for kind,ext in [('NES','nes'),('SEGA','md'),('SNES','sfc')]:
 s+='echo RUN-'+kind+'\n/test/mednafen '+shlex.join(options(kind))+' /test/dummy.'+ext+' > /tmp/engine 2>&1 &\n'
 s+="""pid=$!
w=""
for n in $(seq 1 80); do
  kill -0 "$pid" || break
  w=$(xdotool search --onlyvisible --pid $pid 2>/dev/null | head -1)
  [ -n "$w" ] && break
  sleep .25
done
if [ -n "$w" ]; then
    echo WINDOW
    xdotool getwindowgeometry "$w"
    xdotool windowfocus "$w" key Right key x key Return
    sleep 1
    xdotool key Escape
fi
for n in $(seq 1 10); do kill -0 "$pid" 2>/dev/null || break; sleep .25; done
kill "$pid" 2>/dev/null || true
wait "$pid"
echo ENGINE-EXIT-$?
tail -17 /tmp/engine
"""
(out/'loops.sh').write_text(s,newline='\n')
