import sys,base64,zlib,time
sys.path.insert(0,'tools')
from v4_usb import Board
from pathlib import Path
import numpy as np
from PIL import Image
def fetch(b,name):
 n=int(b.cmd("sh stat -c '%s' /run/z50-x/root/tmp/frame-z50.z"))
 data=b''
 for i in range(0,n,15000):
  for retry in range(4):
   try:
    t=base64.b64decode(b.cmd("sh dd if=/run/z50-x/root/tmp/frame-z50.z bs=15000 count=1 skip="+str(i//15000)+" 2>/dev/null|base64"))
    assert len(t)==min(n-i,15000)
    data+=t;break
   except Exception:
    if retry==3: raise
 raw=zlib.decompress(data)
 Path('runs/v4w/'+name+'.raw').write_bytes(raw)
 def yuv(a):
  y=np.frombuffer(a[:129600],dtype='u1').reshape(270,480)
  c=np.frombuffer(a[129600:],dtype='u1').reshape(135,240,2)
  print('mean,std',y.mean(),y.std(),c.mean((0,1)),c.std((0,1)),flush=True)
  return np.dstack([y,c.repeat(2,0).repeat(2,1)])
 Image.fromarray(np.vstack([yuv(raw[i:i+194400]) for i in range(0,len(raw),194400)]),'YCbCr').convert("RGB").save('runs/v4w/'+name+'.png')
def grab(b,name):
 code="""import mmap,zlib,struct
f=mmap.mmap(3,2097152,flags=1,prot=1,offset=0xdfe00000)
def p(o,n):
 return b''.join(f[o+720*i:o+720*i+480] for i in range(n))
raw=b''.join(p(b+172*720,270)+p(b+0x50000+307*720,135) for b in (0,0xa0000,0x140000))
open('/tmp/frame-z50.z','wb').write(zlib.compress(raw,1))
print('frame-ready')"""
 print(b.check("sh chroot /run/z50-x/root /usr/bin/python3 -I -S -c \"exec(__import__('base64').b64decode('"+base64.b64encode(code.encode()).decode()+"'))\" 3</dev/mem","frame-ready"))
 fetch(b,name)
if __name__=="__main__":
 with Board() as b:
  if sys.argv[1]=='files':
   print(b.check("""user w=$(xdotool search --onlyvisible --name '^Quick Files$'|head -1); test -n "$w" && test "$(readlink /proc/$(pidof quick)/cwd)" = /media/Card/DCIM/100NZ_50 && test "$(ls -U /media/Card/DCIM/100NZ_50|sed -n 3p)" = DSC_0002.MOV && xdotool mousemove --window "$w" 175 177 click 1 && sleep .5 && xdotool mousemove --window "$w" 542 340 click 1 && echo LAUNCHED""","LAUNCHED"))
   print(b.cmd("""user sleep 3; xwininfo -root -tree|grep -E 'Quick|Video'; cat /run/user/1000/ui-check.log; if test "$(xdotool getwindowfocus getwindowname)" = 'Z50 Video'; then xdotool key space; fi; sleep 1; ps -eo pid,comm|grep -E 'movie|media'"""))
  grab(b,sys.argv[1])
