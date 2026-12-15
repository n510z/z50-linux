from build_v4x import *
Y=ROOT/'runs/v4y'
NEW=Y/'release'
def sub_sector(stage,sapp):
    # Never request a whole sector through the direct ROM DMA path.
    # All non-final destinations stay 32-bit aligned. Every 128 reads
    # cross a 4*127*128-byte boundary. Keep the LED alive there.
    old=asm("mov.w r2,#256;cmp r6,r2;it lo;movlo r2,r6;bx lr",0)
    assert stage.count(old)==1
    patch(stage,stage.index(old),old[:4],asm("mov.w r2,#508",0))
    patch(stage,0x3c0,"2804",asm("lsls r0,r5,#23",0))
    struct.pack_into('<I',sapp,0x180,sum(i for i, in struct.iter_unpack('<I',stage))&0xffffffff)
def check():
    old=verify(DEST);new=verify(NEW)
    assert old['ZIMAGE']==new['ZIMAGE']
    for f in ('WIFI4V.BIN','SURF4V.TGZ'):
        assert (DEST/f).read_bytes()==(NEW/f).read_bytes()
    def content(d):return {k:b for k,_,b in records(gzip.decompress((d/'INITRD.GZ').read_bytes()))}
    a,b=content(DEST),content(NEW)
    assert a.keys()==b.keys() and {k for k in b if a[k]!=b[k]}=={'init','etc/z50-desktop/apps-manifest'}
    manifest=json.loads(b['etc/z50-desktop/apps-manifest'])
    pkg=(NEW/'APPS4Y.BIN').read_bytes()
    assert b'APPS4Y.BIN' in b['init'] and sha(pkg)==manifest['SHA256']
    split=manifest['Files'][0]['Size']
    assert pkg[:split]==(DEST/'APPS4X.BIN').read_bytes()[:split] and pkg[split:]==(Y/'movie').read_bytes()
    assert b'stage=init.version v4y' in b['init'] and b'stage=input.touch-retry' in b['init']
    print('INIT-AND-MOVIE-Y-PASS')
if __name__=='__main__':
    build('v4y',NEW,Y/'movie','APPS4Y.BIN',sub_sector)
    check()
