"""One-time repair for the two failed v4 bundles on the identified SR64G."""
from pathlib import Path
import ctypes,os,shutil,sys
sys.path.insert(0,'tools')
from build_v4 import *
from v4_sdr50 import DEST
log=ROOT/'runs/v4r'
card=Path('E:/')
def identify():
    sn=ctypes.c_ulong()
    ok=ctypes.windll.kernel32.GetVolumeInformationW('E:\\',None,0,ctypes.byref(sn),None,None,None,0)
    demand(ok and sn.value==0x4e2a78a5,'wrong card')
identify()
demand('STAGE-PASS' in (log/'stage-tests.log').read_text(),'missing relocation test')
demand('CARD-BASELINE-PASS' in (log/'baseline.log').read_text(),'missing baseline')
pairs=[(OUT,BOOT/'backup-v4-hs',card/'linux-backup-linux3-v4-hs',log/'failed-hs'),(DEST,BOOT,card,log/'failed')]
for src,dst,target,old in pairs:
    verify(src)
    for n in NAMES:
        demand((target/n).read_bytes()==(dst/n).read_bytes()==(old/n).read_bytes(),'unexpected source '+str(target/n))
        if n not in ('SAPP.BIN','LNXSTG.BIN'):demand((old/n).read_bytes()==(src/n).read_bytes(),'unrelated change '+n)
    for n in ('SAPP.BIN','LNXSTG.BIN'):
        staged=target/(n+'.v4r-tmp')
        data=(src/n).read_bytes()
        with staged.open('xb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        demand(staged.read_bytes()==data,str(staged))
for src,dst,target,old in pairs:
    identify()
    for n in ('SAPP.BIN','LNXSTG.BIN'):
        os.replace(target/(n+'.v4r-tmp'),target/n)
    for n in ('SAPP.BIN','LNXSTG.BIN','SAPP_BASE.BIN','LNXSTG_BASE.BIN','boot_info.json'):
        shutil.copyfile(src/n,dst/n)
    h=verify(src)
    demand(verify(target)==verify(dst)==h,'readback')
    print(target,'matches',dst,h,flush=True)
for n in NAMES:demand((OLD/n).read_bytes()==(card/'linux-backup-linux3-v3d'/n).read_bytes(),'v3d')
print('VERIFIED V4R AND BACKUPS')
