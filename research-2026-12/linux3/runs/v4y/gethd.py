from pathlib import Path
import sys,base64,hashlib,time
sys.path.insert(0,'tools')
from v4_usb import Board
y=Path('runs/v4y')
src='/run/z50-log/DCIM/100NZ_50/DSC_0001.MOV'
out=y/'source.mov'
n=32611114
with Board() as b:
 h=b.cmd('sha256 '+src,60).split()[0]
 print(h,flush=True)
 assert len(h)==64 and int(b.cmd('sh stat -c %s '+src))==n
 if not out.exists():out.write_bytes(Path('runs/v4x/hd-start.bin').read_bytes()[:7864320])
 def copy(f,n,c,out):
  with out.open('r+b') as w:
   i=out.stat().st_size//c
   w.seek(i*c)
   for j in range(i,(n+c-1)//c):
    for k in range(4):
     try:data=base64.b64decode(b.cmd(f'sh dd if={f} bs={c} skip={j} count=1 2>/dev/null|base64',25))
     except ValueError:continue
     if len(data)==min(c,n-j*c):break
    else:raise ValueError(j)
    w.write(data)
    if j%16==0:print(j*c,flush=True)
 copy(src,n,22080,out)
 assert hashlib.sha256(out.read_bytes()).hexdigest()==h
 print('HD-PASS',flush=True)
