"""Install the externally built Linux3 v4z release on the verified Nikon SD only."""
from pathlib import Path
import hashlib,json,ctypes,sys,os,shutil,gzip
here=Path(__file__).resolve().parent
root=here.parents[2]
host=root.parent/'linux4'
sys.path.insert(0,str(host/'tools'))
import build_v4z as v
sd=Path('E:/')
tag='20261214-002502'
src=host/'output'/tag
local=root/'boot'
bak=here/'before'
new=here/'release'
rescue=sd/'linux-backup-linux3-v4y'
change=['SAPP.BIN','INITRD.GZ','ZIMAGE','Z50.DTB','LNXSTG.BIN']
ap='APPS4Z.BIN'
oldnames=change+['APPS4Y.BIN','WIFI4V.BIN','SURF4V.TGZ']
newnames=change+[ap,'WIFI4V.BIN','SURF4V.TGZ']
def need(ok,desc):
 if not ok:raise RuntimeError(desc)
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hashes(p,names):return {n:sha(p/n) for n in names}
def check(p,data):
 for n,h in data.items():need(sha(p/n)==h,str(p/n))
def copy(f,g,h,card=False):
 need(not g.exists(),g)
 with f.open('rb') as a,g.open('xb') as b:
    shutil.copyfileobj(a,b,1024*1024);b.flush()
    if card:os.fsync(b.fileno())
 need(sha(g)==h,g)
def identity():
 label=ctypes.create_unicode_buffer(256);fs=ctypes.create_unicode_buffer(256);serial=ctypes.c_ulong()
 need(ctypes.windll.kernel32.GetVolumeInformationW(str(sd),label,256,ctypes.byref(serial),None,None,fs,256),'volume')
 need(label.value.strip()=='NIKON Z 50' and fs.value.lower()=='exfat' and shutil.disk_usage(sd).total==63831015424,'wrong card')
 need((sd/'DCIM').is_dir() and (sd/'Z50LINUX/HOME95.IMG').is_file(),'wrong layout')
 return serial.value
def replace_file(a,b):
 if not ctypes.windll.kernel32.MoveFileExW(str(a),str(b),9):raise ctypes.WinError()
def checked_release():
 data={s[66:]:s[:64] for s in (src/'SHA256.txt').read_text().splitlines()}
 need(set(data)==set(newnames+['SAPP_BASE.BIN','LNXSTG_BASE.BIN','System.map','kernel-linux3.config','board-linux3.dts','boot_info.json']),'unexpected list')
 check(src,data)
 need(data['ZIMAGE']=='d556cf0d63f144ff68926ea403afcbcfef91041cc28d7de88cdfe459f755a894','kernel')
 need(sha(host/'runs/v4z/driver.o')==sha(here.parent/'driver.o'),'driver mismatch')
 need(sha(local/'kernel-linux3.config')==data['kernel-linux3.config'],'config')
 log=(host/'logs'/(tag+'.log')).read_text(encoding='utf8')
 for part in ['BOOT-Z-PASS','INITRD-X-PASS','PASS tests-z','PASS nosd-z','PASS click-z','ARM-PASS','WIFI-PACKAGE-PASS','ГОТОВО за','KERNEL_SHA='+data['ZIMAGE'],*[data[n] for n in change]]:
    need(part in log,part)
 need(all(p not in log for p in ['--- FAIL','ARM-FAIL','panic:','CLOSE-FAIL']),'test failure')
 lab=host/'runs/v4'
 need((lab/'uImage-z').read_bytes()[64:]==(src/'ZIMAGE').read_bytes(),'uImage')
 stage=(src/'INITRD.GZ').read_bytes()
 for test,marks in [('click',['SPEED-PASS','KEYS-PASS','READER-PASS','stage=desktop.x11-ready','X11-CHECK-END']),('nosd',['NO-SD-END','stage=sd.device-timeout']),('tests',['ARM-PASS','WIFI-PACKAGE-PASS'])]:
    with (lab/(test+'-z.gz')).open('rb') as f:need(f.read(len(stage))==stage,test+' image')
    txt=(lab/(test+'-z.log')).read_text(errors='replace')
    for mark in marks:need(mark in txt,mark)
    if test=='click':need(txt.count('CLOSE-PASS')==2,'close')
 img={name:b for name,_,b in v.records(gzip.decompress(stage))}
 apps=json.loads(img['etc/z50-desktop/apps-manifest'])
 need(apps['SHA256']==data[ap] and ap.encode() in img['init'] and b'stage=init.version v4z' in img['init'],'apps manifest')
 need(img['init']==(here.parent/'init').read_bytes() and img['etc/z50-desktop/media']==(here.parent/'media').read_bytes() and (src/ap).read_bytes().endswith((here.parent/'movie').read_bytes()),'app binaries')
 v.verify_z(src)
 return data
def prepare():
 vol=identity()
 data=checked_release()
 print('PASS 14 hashes, kernel, boot stages, ARM, X11, apps',flush=True)
 prev=root/'runs/v4y/release'
 v.verify(prev);v.verify(local)
 old=hashes(prev,oldnames)
 check(local,old);check(sd,old)
 for f in ['WIFI4V.BIN','SURF4V.TGZ']:need(data[f]==old[f],f)
 need(not (sd/ap).exists() and not rescue.exists() and all(not (sd/(n+'.new')).exists() for n in [ap,*change]),'staged files')
 meta=json.loads((src/'boot_info.json').read_text())
 for f in ['DESK3D','MEDIA3D']:
    need(sha(sd/(f+'.SFS'))==meta[f+'_sha256'],f)
    print(f,'verified',flush=True)
 bak.mkdir();new.mkdir()
 for f in oldnames+['BOOTLOG.BIN','KERNLOG.BIN']:
    copy(sd/f,bak/f,sha(sd/f))
 for f in ['SAPP_BASE.BIN','LNXSTG_BASE.BIN','System.map','board-linux3.dts','boot_info.json','kernel-linux3.config']:
    copy(local/f,bak/f,sha(local/f))
 check(bak,old);v.verify(bak)
 for f,h in data.items():copy(src/f,new/f,h)
 v.verify_z(new)
 need(vol==identity(),'card changed')
 (here/'plan.json').write_text(json.dumps(dict(volume=vol,old=old,new=data),indent=2))
 print('PREPARED',flush=True)
def activate():
 plan=json.loads((here/'plan.json').read_text())
 need(identity()==plan['volume'],'wrong volume')
 old=plan['old'];data=plan['new']
 check(sd,old);check(local,old);check(bak,old);check(new,data);v.verify_z(new)
 need(shutil.disk_usage(sd).free>150*1024**2,'free')
 rescue.mkdir()
 for n,h in old.items():copy(bak/n,rescue/n,h,True)
 check(rescue,old)
 print('CARD BACKUP PASS',flush=True)
 for n in [ap,*change]:
    copy(new/n,sd/(n+'.new'),data[n],True)
 check(sd,{n+'.new':data[n] for n in [ap,*change]})
 need(identity()==plan['volume'],'card changed')
 check(sd,old)
 print('STAGED',flush=True)
 replaced=[]
 try:
    for n in [ap,*change]:
        if n==ap:need(not (sd/ap).exists(),ap)
        replace_file(sd/(n+'.new'),sd/n)
        replaced.append(n)
        print('ACTIVE',n,flush=True)
    check(sd,{n:data[n] for n in newnames})
    v.check_stage(*[(sd/f).read_bytes() for f in v.NAMES])
 except Exception:
    if identity()==plan['volume']:
        for n in change:
            if n in replaced:
                a=sd/(n+'.rollback')
                copy(bak/n,a,old[n],True)
                replace_file(a,sd/n)
        check(sd,old);print('ROLLED BACK')
    raise
 print('CARD VERIFIED',flush=True)
 finish_local()
def finish_local():
 plan=json.loads((here/'plan.json').read_text())
 need(identity()==plan['volume'],'volume')
 data=plan['new']
 check(bak,plan['old']);check(rescue,plan['old'])
 check(sd,{n:data[n] for n in newnames});v.check_stage(*[(sd/f).read_bytes() for f in v.NAMES])
 check(new,data);v.verify_z(new)
 print('CARD RE-READ 8/8, CRC AND BOTH BACKUPS OK',flush=True)
 for n,h in data.items():
    a=local/n
    if a.exists() and sha(a)==h:continue
    if a.exists():need((bak/n).is_file() and sha(a)==sha(bak/n),'local changed '+n)
    shutil.copyfile(new/n,a)
    need(sha(a)==h,n)
 tmp=local/'board-linux3.dts.v4z-stage'
 if tmp.exists() and sha(tmp)==data['board-linux3.dts']:tmp.unlink()
 rel=here.parent/'release'
 rel.mkdir(exist_ok=True)
 for n,h in data.items():
    if not (rel/n).exists():copy(new/n,rel/n,h)
 check(rel,data)
 for n,t in [('ZIMAGE','Image'),('System.map','System.map'),('kernel-linux3.config','kernel-linux3.config')]:
    if not (here.parent/t).exists():copy(new/n,here.parent/t,data[n])
    need(sha(here.parent/t)==data[n],t)
 check(local,data);v.verify_z(local)
 print('LOCAL VERIFIED')
if __name__=='__main__':{'prepare':prepare,'activate':activate,'finish':finish_local}[sys.argv[1]]()
