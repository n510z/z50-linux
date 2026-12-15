from pathlib import Path
import lzma,sys,time
sys.path.insert(0,'tools')
from v4_usb import Board
src=Path('runs/v4t/movie')
z=src.with_suffix('.xz')
z.write_bytes(lzma.compress(src.read_bytes(),check=lzma.CHECK_CRC32,preset=3))
print(z.stat().st_size)
with Board() as b:
 b.send(z,'/run/movie.xz')
 print(b.cmd('sh xzcat /run/movie.xz > /run/movie.t && chmod 755 /run/movie.t && mv /run/movie.t /run/movie && echo OK'))
 for n in ['0001','0002','0003','0006','0011']:
  print(n,b.cmd('sh /run/movie -movie -probe -frames 4 -file /run/z50-log/DCIM/100NZ_50/DSC_'+n+'.MOV'),flush=True)
