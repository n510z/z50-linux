from build_v4 import *
import shutil
from early_v4w import accelerate
W=ROOT/'runs/v4w'
V=W/'before'
DEST=W/'release'
def build(ram):
    verify(V)
    DEST.mkdir(exist_ok=True)
    for f in ('ZIMAGE','WIFI4V.BIN','SURF4V.TGZ','Z50.DTB','board-linux3.dts'):
        shutil.copyfile(V/f,DEST/f)
    shutil.copyfile(OUT/'APPS4W.BIN',DEST/'APPS4W.BIN')
    (DEST/'INITRD.GZ').write_bytes(ram)
    d=bytearray((V/'Z50.DTB').read_bytes())
    struct.pack_into('>I',d,0xf0,0xa8100000+len(ram))
    (DEST/'Z50.DTB').write_bytes(d)
    (DEST/'board-linux3.dts').write_text(re.sub(r'initrd-end=<0x[0-9a-f]+>',f'initrd-end=<{0xa8100000+len(ram):#x}>',(V/'board-linux3.dts').read_text()))
    for suffix in ('','_BASE'):
        st,sp='LNXSTG'+suffix+'.BIN','SAPP'+suffix+'.BIN'
        a,b=bytearray((V/st).read_bytes()),bytearray((V/sp).read_bytes())
        patch_chain(d,ram,a,b)
        print(accelerate(a,b))
        (DEST/st).write_bytes(a)
        (DEST/sp).write_bytes(b)
    meta=json.loads((V/'boot_info.json').read_text())
    meta['version']='v4w'
    for name in NAMES+['APPS4W.BIN','LNXSTG_BASE.BIN','SAPP_BASE.BIN']:
        tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(name,Path(name).stem)
        data=(DEST/name).read_bytes()
        meta[tag+'_bytes']=len(data)
        meta[tag+'_sha256']=sha(data)
    (DEST/'boot_info.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(verify(DEST))
if __name__=='__main__':
    build((OUT/'INITRD.GZ').read_bytes())
