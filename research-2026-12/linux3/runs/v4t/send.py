from pathlib import Path
import lzma,sys,time
sys.path.insert(0,'tools')
from v4_usb import Board
with Board() as b:
 for arg in sys.argv[1:]:
  src,target=arg.split('=',1)
  z=Path('runs/v4t/tmp.xz')
  z.write_bytes(lzma.compress(Path(src).read_bytes(),check=lzma.CHECK_CRC32,preset=3))
  print(src,z.stat().st_size,flush=True)
  b.send(z,'/run/v4t.xz')
  b.check(f'sh xzcat /run/v4t.xz > {target}.tmp && chmod 755 {target}.tmp && mv {target}.tmp {target} && echo COPIED','COPIED')
  print('installed',target,flush=True)
