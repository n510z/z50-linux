"""One Z50 exFAT card. Verified 014306 <-> Retro 24, including the new apps manifest."""
import sys, shutil, gzip, json
from pathlib import Path
from install import sd,identity,require,check,base,work,root
from build_v4z import verify_z,records
from early1 import sha

version='20261214-033503'
lab=work/('card-'+version)
previous=work/'card-20261214-014306/release'
peer=lab/'release'
backup=lab/'before'
extra=sd/('linux-backup-linux3-'+version)
names=['APPS4Z.BIN','INITRD.GZ','Z50.DTB','LNXSTG.BIN','SAPP.BIN']
unchanged=['ZIMAGE','WIFI4V.BIN','SURF4V.TGZ','RETRO/PLAYER.TGZ']
prior='bd4b8dd9e9b2a6737a2513a7b9b5783c9d91c5c8ac389811ecb1e5ea74bc69bd'
target='ef01936a9366ceea970846ba9b8d0c822531d87879e24135b729bd2d64be7a6c'

def get(folder,suffix=''):
    return {n:(folder/(n+suffix)).read_bytes() for n in names}

def validate(data):
    check(data)
    fs={n:b for n,_,b in records(gzip.decompress(data['INITRD.GZ']))}
    app=json.loads(fs['etc/z50-desktop/apps-manifest'])
    require(app['SHA256']==sha(data['APPS4Z.BIN']),'apps manifest')

def kit(folder,expected):
    raw=(folder/'SHA256.txt').read_bytes()
    require(sha(raw)==expected,'manifest hash')
    hashes={n:h for h,n in (s.split('  ',1) for s in raw.decode().splitlines())}
    require(len(hashes)==15 and set(names+unchanged)<=hashes.keys(),'manifest')
    for n,h in hashes.items():
        p=folder/n
        require(p.resolve().is_relative_to(folder.resolve()) and sha(p.read_bytes())==h,n)
    verify_z(folder)
    validate(get(folder))
    print('KIT-15-PASS',folder,flush=True)
    return hashes

def confirm(expected):
    identity()
    for name in ['DCIM','ROMS/NES','ROMS/SEGA','ROMS/SNES']:
        require((sd/name).is_dir(),name)
    require((sd/'Z50LINUX/HOME95.IMG').is_file(),'home missing')
    data=get(sd)
    for n in names+unchanged:
        h=sha(data[n] if n in data else (sd/n).read_bytes())
        require(h==expected[n],'card mismatch '+n)
        print(n,h)
    validate(data)
    print('ALL-9-CARD-FILES-PASS',flush=True)
    return data

def main(op):
    require(__debug__ and op in ('install','restore','check'),'expected install/restore/check without -O')
    identity()
    old=kit(previous,prior)
    if op=='install':
        require('found no problems' in (lab/'chkdsk-before.txt').read_text(encoding='utf-8-sig'),'check media')
        folder=root.parent/'linux4/output'/version
        kit(folder,target)
        if not peer.exists():shutil.copytree(folder,peer)
        for suffix in ('.log','-export-check.log'):
            p=root.parent/'linux4/logs'/(version+suffix)
            log=p.read_bytes()
            if suffix!='.log':
                for mark in (b'PASS click-z',b'RETRO-KEYS-PASS',b'RETRO-EXIT-PASS',b'EARLY-3-PASS',b'RETRO-EXPORT-PASS',b'SHA256 readback PASS 15/15'):
                    require(mark in log,mark)
            if not (lab/p.name).exists():base.store(lab/p.name,log)
            require((lab/p.name).read_bytes()==log,'log changed')
    new=kit(peer,target)
    info=json.loads((peer/'boot_info.json').read_bytes())
    require(str(info['retro_release'])=='24' and info['early_lcd']=='early3','version')
    require({n for n in names+unchanged if old[n]!=new[n]}==set(names),'unexpected delta')
    if op=='check':
        confirm(new)
        require(get(backup)==get(extra)==get(previous),'backup')
        print('BOTH-BACKUPS-PASS')
        return
    require(not any((sd/(n+s)).exists() for n in names for s in ('.new','.rollback')),'unfinished transaction')
    if op=='install':
        original=confirm(old)
        require(not backup.exists() and not extra.exists(),'already backed up')
        backup.mkdir()
        for n in names+['BOOTLOG.BIN','KERNLOG.BIN']:base.store(backup/n,(sd/n).read_bytes())
        require(get(backup)==original,'backup')
        identity()
        extra.mkdir()
        for n in names:base.store(extra/n,original[n])
        desired=get(peer)
    else:
        original=confirm(new)
        old,new=new,old
        desired=get(backup)
    require(get(backup)==get(extra)==get(previous),'backup')
    print('BOTH-BACKUPS-PASS',flush=True)
    for n in names:require(sha(desired[n])==new[n],n)
    identity()
    for n in names:base.store(sd/(n+'.new'),desired[n])
    require(get(sd,'.new')==desired,'staging')
    identity()
    require(get(sd)==original,'card changed')
    moved=[]
    try:
        for n in names:
            base.move(sd/(n+'.new'),sd/n)
            moved.append(n)
        confirm(new)
    except BaseException:
        identity()
        for n in reversed(moved):
            tmp=sd/(n+'.rollback')
            base.store(tmp,original[n])
            base.move(tmp,sd/n)
        confirm(old)
        raise
    print(op,'PASS')

if __name__=='__main__':
    main(sys.argv[1])
