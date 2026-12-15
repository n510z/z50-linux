import sys,base64,zlib,struct
from pathlib import Path
from PIL import Image
sys.path.insert(0,'tools')
from v4_usb import Board
with Board() as b:
 print(b.cmd("user xwininfo -root -tree|grep 'Z50 Keys'; jwm -p -f /opt/z50/jwmrc; ls -l /run/user/1000/Xvfb_screen0; grep toggle /opt/z50/jwmrc"))
 data=b.cmd("""user python3 -B -c 'import base64,zlib; print(base64.b64encode(zlib.compress(open("/run/user/1000/Xvfb_screen0","rb").read()[-54*720*4:])).decode())'""")
 Image.frombytes("RGB",(720,54),zlib.decompress(base64.b64decode(data)),"raw","BGRX").save('runs/v4v/tray.png')
