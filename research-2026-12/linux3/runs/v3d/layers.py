import lab,struct
from pathlib import Path
files=['DESK3D.SFS','MEDIA3D.SFS']
for filename,mb in zip(files,[450,190]):
 with open(filename,'wb') as f: f.truncate(mb<<20)
lab.run('layers','''mkdir /data
mount -t tmpfs -o size=1900M tmpfs /data
cd /data
repack() {
  unsquashfs -no-progress -processors 2 -d tree "$1"
  mksquashfs tree packed -noappend -comp lz4 -b 131072 -processors 2 -mem 160M -no-progress -mkfs-time "$3"
  unsquashfs -s packed
  unsquashfs -no-progress -processors 2 -d other packed
  (cd tree; find . -type f -print0 | sort -z | xargs -0 sha256sum) > a.list
  (cd other; find . -type f -print0 | sort -z | xargs -0 sha256sum) > b.list
  wc -l a.list b.list
  cmp a.list b.list
  unsquashfs -lln "$1" > a.meta
  unsquashfs -lln packed > b.meta
  cmp a.meta b.meta
  dd if=packed of="$2" bs=1M
  sync
  sha256sum packed
  rm -rf /data/tree /data/other /data/packed
}
repack /dev/vda /dev/vdc %s
repack /dev/vdb /dev/vdd %s'''%tuple(struct.unpack_from('<I',open(f,'rb').read(12),8)[0] for f in ('original/DESK93.SFS','original/MEDIA93.SFS')),[(f,'on') for f in ('original/DESK93.SFS','original/MEDIA93.SFS')]+[(f,'off') for f in files])
if b'\nLAB-PASS' not in Path('layers.log').read_bytes(): raise Exception('repack failed')
import hashlib
for file in files:
 with open(file,'r+b') as f:
  size=struct.unpack_from('<Q',f.read(96),40)[0];assert size>70000000
  f.truncate((size+4095)&~4095)
 assert hashlib.sha256(Path(file).read_bytes()).hexdigest().encode() in Path('layers.log').read_bytes()
