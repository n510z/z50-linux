from readcam import *
from time import sleep
def check(b,tag):
 code="""import mmap,zlib,hashlib
f=mmap.mmap(3,2097152,flags=1,prot=1,offset=0xdfe00000)
def rows(o,y,h):
 return b''.join(f[o+i*720:o+(i+1)*720] for i in range(y,y+h))
raw=b''
for base in (0,1048576):
 y=rows(base,0,480)
 c=rows(base+524288,0,480)
 def digest(a):return hashlib.sha256(a).hexdigest()[:20]
 print('YC',digest(y[720*100:720*322]),digest(c[720*100:720*322]),'bars',digest(y[720*42:720*85]))
 raw+=b''.join(y[i*720:(i+1)*720:2]+c[i*720:(i+1)*720] for i in range(0,480,2))
open('/tmp/stillTAG.z','wb').write(zlib.compress(raw,1))
print('frame-ready')""".replace('TAG',tag)
 print(tag,b.check("sh chroot /run/z50-x/root /usr/bin/python3 -I -S -c \"exec(__import__('base64').b64decode('"+base64.b64encode(code.encode()).decode()+"'))\" 3</dev/mem","frame-ready"),flush=True)
with Board() as b:
 print(b.cmd("sh cat /proc/sys/kernel/random/boot_id; dmesg|grep -E 'loader.timers|movie.stop|display.x11-frame'; pidof movie"))
 b.check("sh ! pidof movie && ! pidof media && echo FREE","FREE")
 print(b.cmd("user setsid /opt/z50/media /media/Card/DCIM/SINTEL1080.MP4 </dev/null >/tmp/sintel-ui.log 2>&1 &"))
 sleep(4)
 print(b.cmd("sh pidof movie; dmesg | grep movie | tail -4"))
 b.check("""user test "$(xdotool getwindowfocus getwindowname)" = 'Z50 Video' && xdotool key space && echo PAUSE""","PAUSE")
 sleep(1)
 check(b,'on')
 b.check("""user test "$(xdotool getwindowfocus getwindowname)" = 'Z50 Video' && xdotool mousemove 370 230 click 1 && echo CLICK""","CLICK")
 sleep(1)
 check(b,'off')
 print(b.cmd("""user test "$(xdotool getwindowfocus getwindowname)" = 'Z50 Video' && xdotool key space && echo PLAY"""))
 sleep(19)
 print(b.cmd("sh dmesg|grep movie | tail -6; pidof movie || true"))
 print(b.cmd("""user if ! pidof movie && test "$(xdotool getwindowfocus getwindowname)" = 'Z50 Video'; then xdotool key q; fi"""))
