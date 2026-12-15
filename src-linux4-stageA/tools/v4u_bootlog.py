"""Read a saved BOOTLOG.BIN or decode the live 512-byte report via COM3."""
import sys,struct,base64
from pathlib import Path

def report(b):
    if len(b)!=512 or b[:4]!=b'SLG1':raise ValueError('invalid BOOTLOG.BIN')
    w=struct.unpack('<128I',b)
    if sum(w[:16])&0xffffffff:raise ValueError("incomplete report checksum")
    print(f'stage={w[1]:#x} frequency={w[3]} counter-low={w[14]} target={w[10]:#x}')
    if w[3]!=48000000 or not w[110]:
        print('No v4u file stamps or unsupported clock')
        return
    for i,n in enumerate(['ZIMAGE','Z50.DTB','INITRD.GZ']):
        a,r,c=w[110+i*3:113+i*3]
        if not all([a,r,c]):
            print(n,'incomplete',a,r,c)
            return
        print(f'{n:10} read {((r-a)&0xffffffff)/w[3]:.3f}s  CRC {((c-r)&0xffffffff)/w[3]:.3f}s')
    ticks=sum((w[i]-w[i-1])&0xffffffff for i in range(111,119))
    print(f'files span {ticks/w[3]:.3f}s (adjacent intervals <89.478s)')
    start,stop,post=struct.unpack_from('<3Q',b,368)
    if 0<start<stop<w[3]*1200 and 0<post<w[3]*1200 and stop-start>=ticks:
        print(f'entry={start/w[3]:.3f}s io-phase={(stop-start)/w[3]:.3f}s remap={post/w[3]:.3f}s total={(stop+post)/w[3]:.3f}s')
if __name__=='__main__':
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open('rb') as f:b=f.read(512)
    else:
        from v4_usb import Board
        with Board() as board:
            b=base64.b64decode(board.cmd("sh dd if=/run/z50-log/BOOTLOG.BIN bs=512 count=1 2>/dev/null|base64"))
    report(b)
