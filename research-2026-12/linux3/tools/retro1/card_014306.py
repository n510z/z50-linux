"""Apply the verified 014306 apps-only build over Retro 1, or reverse it."""
import sys, shutil, hashlib, json, gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from install import sd,identity,require,check,names,get,base,work,root
from build_v4z import verify_z,records
from early1 import sha
version='20261214-014306'
lab=work/('card-'+version)
folder=root.parent/'linux4/output'/version
backup=lab/'before'
secondary=sd/('linux-backup-linux3-'+version)
static=['ZIMAGE','APPS4Z.BIN','WIFI4V.BIN','SURF4V.TGZ','RETRO/PLAYER.TGZ']

def confirm(data):
    identity()
    require(get(sd)==data,'readback mismatch')
    check(data)
    for n in static:require(sha((sd/n).read_bytes())==hashes[n],n)
    for sub in ['NES','SEGA','SNES']:require((sd/'ROMS'/sub).is_dir(),sub)
    for n,b in data.items():print(n,len(b),sha(b))
    print('ALL-9-CARD-FILES-PASS',flush=True)

if __name__=='__main__':
    op=sys.argv[1]
    require(__debug__ and op in ('install','check','restore'),'install/check/restore without -O')
    identity()
    require((sd/'Z50LINUX/HOME95.IMG').is_file() and (sd/'DCIM').is_dir(),'unexpected card')
    peer=lab/'release'
    if op=='install':
        log=(root.parent/'linux4/logs'/(version+'.log')).read_text(encoding='utf8')
        for m in ('ГОТОВО за','PASS click-z','ARM-PASS','BOOT-Z-PASS','RETRO-EXPORT-PASS','EARLY2-INITRD-PASS'):
            require(m in log,m)
        require('found no problems' in (lab/'chkdsk-before.txt').read_text(),'chkdsk')
        require(not peer.exists() and not backup.exists() and not secondary.exists(),'already saved')
        verify_z(folder)
        shutil.copytree(folder,peer)
        shutil.copyfile(root.parent/'linux4/logs'/(version+'.log'),lab/'build.log')
    hashes={n:h for h,n in (l.split('  ',1) for l in (peer/'SHA256.txt').read_text().splitlines())}
    require(len(hashes)==15 and all(n in hashes for n in names+static),'manifest')
    for n,h in hashes.items():
        require((peer/n).resolve().is_relative_to(peer.resolve()) and sha((peer/n).read_bytes())==h,n)
    verify_z(peer)
    new=get(peer)
    old=get(work/'release')
    check(old);check(new)
    def unpack(b):return {n:v for n,_,v in records(gzip.decompress(b))}
    a,b=unpack(old['INITRD.GZ']),unpack(new['INITRD.GZ'])
    require({n for n in a.keys()|b.keys() if a.get(n)!=b.get(n)}=={'init'},'unexpected ramdisk changes')
    require(b'snapshotBands' in b['init'] and hashes[static[-1]].encode() in b['etc/z50-desktop/mount.sh'],'apps')
    print('KIT-15-PASS desktop snapshotBands present, Retro unchanged')
    if op=='check':
        confirm(new)
        require(get(backup)==get(secondary)==old,'backup')
        sys.exit(0)
    if op=='install':
        confirm(old)
        backup.mkdir()
        for n in names+['BOOTLOG.BIN','KERNLOG.BIN']:base.store(backup/n,(sd/n).read_bytes())
        secondary.mkdir()
        for n in names:base.store(secondary/n,(backup/n).read_bytes())
        require(get(backup)==get(secondary)==old,'backup')
        print('BOTH-BACKUPS-PASS',flush=True)
    else:
        require(get(backup)==get(secondary)==old,'backup')
        confirm(new)
        old,new=new,old
    require(not any((sd/(n+s)).exists() for n in names for s in ('.new','.rollback')),'unfinished transaction')
    for n in names:base.store(sd/(n+'.new'),new[n])
    identity()
    require(get(sd)==old,'card contents changed')
    moved=[]
    try:
        for n in names:
            base.move(sd/(n+'.new'),sd/n)
            moved.append(n)
        confirm(new)
    except Exception:
        identity()
        for n in reversed(moved):
            tmp=sd/(n+'.rollback')
            base.store(tmp,old[n]);base.move(tmp,sd/n)
        confirm(old)
        raise
    print(op,'PASS')
