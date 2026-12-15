"""Offline recovery for the known SR64G only. Keep HOME, media, and logs intact."""
from build_v4 import *
import sys,ctypes,os
def recover(choice,apply=False):
    card=Path('E:/')
    serial=ctypes.c_ulong()
    ok=ctypes.windll.kernel32.GetVolumeInformationW('E:\\',None,0,ctypes.byref(serial),None,None,None,0)
    demand(ok and serial.value==0x4E2A78A5,'wrong card')
    src=OLD if choice=='v3d' else BOOT/'backup-v4-hs'
    if choice=='v3d':
        check_stage(*[(src/n).read_bytes() for n in NAMES])
    else:
        verify(src)
    info=json.loads((src/'boot_info.json').read_text())
    for n in ['DESK3D.SFS','MEDIA3D.SFS']:
        demand((card/n).stat().st_size==info[Path(n).stem+'_bytes'],n)
    for n in NAMES:
        tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(n,Path(n).stem)
        h=sha((src/n).read_bytes())
        demand(info[tag+'_sha256']==h,n)
        print(n,h)
    if not apply:return
    order=['SAPP.BIN','ZIMAGE','INITRD.GZ','Z50.DTB','LNXSTG.BIN']
    for n in order:
        dst=card/(n+'.restore')
        data=(src/n).read_bytes()
        with dst.open('xb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        demand(dst.read_bytes()==data,n)
    for n in order:
        os.replace(card/(n+'.restore'),card/n)
    for n in order:demand((card/n).read_bytes()==(src/n).read_bytes(),n)
    print('verified recovery',choice)
if __name__=='__main__':
    demand(sys.argv[1] in ('v3d','v4-hs'),'choose v3d or v4-hs')
    recover(sys.argv[1],sys.argv[2:]==['--apply'])
