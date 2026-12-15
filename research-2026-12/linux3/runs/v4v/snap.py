from pathlib import Path
import sys,base64,zlib
sys.path.insert(0,'tools')
from v4_usb import Board
from PIL import Image
with Board() as b:
 print(b.cmd('sh cat /proc/uptime; tail -5 /run/nettest.log; date -u'))
 x=b.cmd("user xwininfo -root -tree | grep -Ei 'netsurf|google|browser' | head -5")
 print(x)
 if 'NetSurf' not in x and 'Netsurf' not in x and 'Browser' not in x:sys.exit(0)
 code="""import zlib,base64
a=open('/run/user/1000/Xvfb_screen0','rb').read()[-720*480*4:]
raw=zlib.compress(a,1)
open('/run/user/1000/net.snap','wb').write(raw)
print(len(raw))"""
 n=int(b.cmd("user python3 -B -c \"exec(__import__('base64').b64decode('"+base64.b64encode(code.encode()).decode()+"'))\""))
 data=b''
 for i in range(0,n,6144):
  data+=base64.b64decode(b.cmd('user dd if=/run/user/1000/net.snap bs=6144 count=1 skip='+str(i//6144)+' 2>/dev/null|base64'))
 Image.frombytes('RGB',(720,480),zlib.decompress(data),'raw','BGRX').save('runs/v4v/'+sys.argv[1]+'.png')
