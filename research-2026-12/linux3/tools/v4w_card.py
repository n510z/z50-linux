"""Install v4w on the previously verified test card. No ROM or raw volume writes."""
import os,sys,json,hashlib,shutil
from pathlib import Path
from v4w_install import main as validate, S, T, OUT, BOOT, NAMES, verify, demand
SD=Path('E:/')
order=['APPS4W.BIN','INITRD.GZ','Z50.DTB','SAPP.BIN','LNXSTG.BIN']
backup=SD/'linux-backup-linux3-v4v'
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(src,dst):
    with src.open('rb') as r,dst.open('xb') as w:
        shutil.copyfileobj(r,w,1024*1024)
        w.flush()
        os.fsync(w.fileno())
    demand(digest(dst)==digest(src),'write mismatch '+str(dst))
def check(root,hashes):
    for n,h in hashes.items():
        demand(digest(root/n)==h,str(root/n))
        print('verified',root/n,h,flush=True)
def install():
    validate('check')
    old=verify(S)
    new=verify(OUT)
    old.update({n:digest(S/n) for n in ['SURF4V.TGZ','WIFI4V.BIN']})
    new.update({n:digest(OUT/n) for n in ['SURF4V.TGZ','WIFI4V.BIN','APPS4W.BIN']})
    demand((SD/'DCIM/100NZ_50/DSC_0001.MOV').stat().st_size==32611114,'wrong card')
    demand(shutil.disk_usage(SD).free>100*1024*1024,'space')
    demand(not (SD/order[0]).exists() and not backup.exists(),'prior attempt')
    for n in order+['ZIMAGE']:
        demand(not (SD/(n+'.new')).exists(),'pending stage')
    check(T/'card-before',old)
    check(SD,old)
    check(BOOT,old)
    if sys.argv[1:]==['check']:return
    demand(sys.argv[1:]==['install'],'check or install')
    backup.mkdir()
    for n in old:put(SD/n,backup/n)
    check(backup,old)
    for n in order:put(OUT/n,SD/(n+'.new'))
    check(SD,{n+'.new':new[n] for n in order})
    changed=[]
    try:
        for n in order:
            os.replace(SD/(n+'.new'),SD/n)
            changed.append(n)
        check(SD,new)
    except Exception:
        for n in order[1:]:
            if n in changed:
                put(backup/n,SD/(n+'.restore'))
                os.replace(SD/(n+'.restore'),SD/n)
        check(SD,old)
        raise
    for p in OUT.iterdir():
        if p.name not in ('ZIMAGE','SURF4V.TGZ','WIFI4V.BIN'):
            shutil.copyfile(p,BOOT/p.name)
    check(BOOT,new)
    demand(verify(BOOT)==verify(OUT),'local boot')
    print('V4W-CARD-PASS',flush=True)
if __name__=='__main__':install()
