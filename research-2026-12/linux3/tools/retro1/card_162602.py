"""One Z50 exFAT card. Verified Retro 29 <-> Retro 32 / Power 27, Early4."""
import sys, shutil, gzip, json
from pathlib import Path
from install import sd,identity,require,check,base,work,root
from build_v4z import verify_z,records
from early1 import sha

version='20261215-162602'
lab=work/('card-'+version)
previous=work/'card-20261214-194135/release'
peer=lab/'release'
backup=lab/'before'
extra=sd/('linux-backup-linux3-'+version)
names=['RETRO/PLAYER.TGZ','INITRD.GZ','Z50.DTB','LNXSTG.BIN','SAPP.BIN']
unchanged=['ZIMAGE','WIFI4V.BIN','SURF4V.TGZ','APPS4Z.BIN']
prior='2b60ab61706b4ad3bf44e5b7bfc304fbfac9eb18ac47b39f926dfe064219f214'
target='80883121a2eda064b4abff2b1c54cb7a1af09ae05b5549e7f73f5ea0ed3e2b8f'
def get(folder,suffix=''):
    return {n:(folder/(n+suffix)).read_bytes() for n in names}

def validate(data,folder):
    check(data)
    fs={n:b for n,_,b in records(gzip.decompress(data['INITRD.GZ']))}
    app=json.loads(fs['etc/z50-desktop/apps-manifest'])
    require(app['SHA256']==sha((folder/'APPS4Z.BIN').read_bytes()),'apps manifest')

def kit(folder,expected):
    raw=(folder/'SHA256.txt').read_bytes()
    require(sha(raw)==expected,'manifest hash')
    hashes={n:h for h,n in (s.split('  ',1) for s in raw.decode().splitlines())}
    require(len(hashes)==15 and set(names+unchanged)<=hashes.keys(),'manifest')
    for n,h in hashes.items():
        p=folder/n
        require(p.resolve().is_relative_to(folder.resolve()) and sha(p.read_bytes())==h,n)
    verify_z(folder)
    validate(get(folder),folder)
    files={n:b for n,_,b in records(gzip.decompress((folder/'INITRD.GZ').read_bytes()))}
    require(hashes['RETRO/PLAYER.TGZ'].encode() in files['etc/z50-desktop/mount.sh'],'retro digest')
    if expected==target:
        require(b'off27 ON -> OFF' in files['init'] and b'stage=off.card-barrier' in files['init'],'power code')
        require(b'/snes27' in files['init'] and b'.z50-ru' in files['etc/z50-desktop/mount.sh'],'desktop 29')
        require(all(x in files['init'] for x in (b'lch29=%d',b'snes-lch29',b'wait_us=%d',b'draw_us=%d')),'display 29')
        require(b'stage=input.pad28' in files['init'] and b'/dev/z50pad' not in files['etc/z50-desktop/mount.sh'],'controller 28')
        require(b'label=" Games "' in files['etc/z50-desktop/jwmrc'],'menu')
        require(b'/dev/snd/pcmC0D0p' in files['etc/z50-desktop/media'],'movie PCM')
        helper=(root.parent/'linux4/runs/v4z/speaker31').read_bytes()
        require(sha(helper)==json.loads((folder/'boot_info.json').read_bytes())['speaker_sha256']=='eec4d9e666f3bac9e3e969560df90fc0d146d5ab0b6bfe2b4b3cd5e2d7742693' and helper in files['init'],'speaker')
        require(b'stage=speaker32.ready' in files['init'] and b'/run/z50-control/pcm31' in files['etc/z50-desktop/media'],'pcm')
        import tarfile
        with tarfile.open(folder/'RETRO/PLAYER.TGZ') as t:
            for name in ['snes25','mednafen']:
                f=t.extractfile(name).read()
                if name=='snes25':
                    require(b'/run/z50-control/snes27' in f and b'/run/z50-control/pcm31' in f and b'snd_pcm_writei' in f,'SNES 28')
                require(f[:5]==b'\x7fELF\x01' and f[18:20]==b'\x28\0',name)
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
    validate(data,sd)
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
        for suffix in ('.log',):
            p=root.parent/'linux4/logs'/(version+suffix)
            log=p.read_bytes()
            if suffix=='.log':
                for mark in (b'PASS click-z',b'RETRO-KEYS-PASS',b'RETRO-EXIT-PASS',b'EARLY-4-PASS',b'POWER-RETRO-29-ARM-PASS',b'LANG-27-CHECK-PASS',b'SNES-VIDEO-PASS',b'SNES-PCM32-PASS',b'RETRO-EXPORT-PASS',b'EARLY2-INITRD-PASS','ГОТОВО за'.encode()):
                    require(mark in log,mark)
            if not (lab/p.name).exists():base.store(lab/p.name,log)
            require((lab/p.name).read_bytes()==log,'log changed')
    new=kit(peer,target)
    info=json.loads((peer/'boot_info.json').read_bytes())
    require(str(info['retro_release'])=='32' and info['audio']=='wm8962-pio32' and info['early_lcd']=='early4' and info['power_off']=='exmcu27' and info['retro_sha256']==new['RETRO/PLAYER.TGZ'],'version')
    require({n for n in names+unchanged if old[n]!=new[n]}==set(names),'unexpected delta')
    def state():
        return {p.relative_to(sd).as_posix():sha(p.read_bytes()) for p in [sd/'Z50LINUX/HOME95.IMG',sd/'Z50LINUX/BTSTORE.IMG']+list((sd/'ROMS/SNES').glob('*.sfc'))}
    if op=='check':
        require(json.loads((lab/'preserve.json').read_bytes())==state(),'home, Bluetooth or game changed')
        print('HOME-BT-SNES-PASS')
        require(all(sha((backup/n).read_bytes())==old[n] for n in names+unchanged),'old backup')
        confirm(new)
        require(get(backup)==get(extra)==get(previous),'backup')
        print('BOTH-BACKUPS-PASS')
        return
    require(not any((sd/(n+s)).exists() for n in names for s in ('.new','.rollback')),'unfinished transaction')
    if op=='install':
        original=confirm(old)
        if not (lab/'preserve.json').exists():base.store(lab/'preserve.json',json.dumps(state()).encode())
        require(json.loads((lab/'preserve.json').read_bytes())==state(),'preservation baseline')
        require(not backup.exists() and not extra.exists(),'already backed up')
        backup.mkdir();(backup/'RETRO').mkdir()
        for n in names+unchanged+['BOOTLOG.BIN','KERNLOG.BIN']:base.store(backup/n,(sd/n).read_bytes())
        (backup/'Z50LINUX').mkdir()
        base.store(backup/'Z50LINUX/POWER.LOG',(sd/'Z50LINUX/POWER.LOG').read_bytes())
        require(get(backup)==original,'backup')
        identity()
        extra.mkdir();(extra/'RETRO').mkdir()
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
            print('COMMIT',n,flush=True)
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
