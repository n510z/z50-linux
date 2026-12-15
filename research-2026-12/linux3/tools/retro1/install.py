"""Verified SD update for the one Z50 test card. Never touch photos or home."""
import json, sys, struct, ctypes, hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import install_early1 as base
from build_v4 import check_stage,NAMES
from early1 import sha,src,root
sd=base.sd
work=root/'runs/retro1'
release=work/'release'
before=work/'before'
spare=sd/'linux-backup-linux3-pre-retro'
names=['INITRD.GZ','Z50.DTB','LNXSTG.BIN','SAPP.BIN']
def require(v,msg):
    if not v:raise RuntimeError(msg)
def identity():
    n=ctypes.create_unicode_buffer(256)
    fs=ctypes.create_unicode_buffer(256)
    serial=ctypes.c_ulong()
    require(ctypes.windll.kernel32.GetVolumeInformationW(str(sd),n,256,ctypes.byref(serial),None,None,fs,256),'no SD')
    require(n.value.strip()=='NIKON Z 50' and fs.value.lower()=='exfat' and serial.value==base.plan['volume'],'wrong SD')
def check(data):
    check_stage((src/'ZIMAGE').read_bytes(),*(data[n] for n in NAMES[1:]))
    require(struct.unpack_from('>I',data['Z50.DTB'],0xf0)[0]==0xa8100000+len(data['INITRD.GZ']),'bad initrd end')
def get(folder):return {n:(folder/n).read_bytes() for n in names}
def main(op):
    require(__debug__ and op in ('install','check','restore-v4z'),'use install/check/restore-v4z without -O')
    identity()
    for n in ['ZIMAGE','APPS4Z.BIN','WIFI4V.BIN','SURF4V.TGZ']:
        require(sha((sd/n).read_bytes())==base.plan['new'][n],n)
    actual=get(sd)
    new=get(release)
    db=json.loads((work/'manifest.json').read_bytes())
    for n,h in db.items():
        b=(release/n).read_bytes()
        require(sha(b)==h,n)
        peer=root.parent/'linux4/runs/retro1/export-test'/('RETRO' if n=='PLAYER.TGZ' else '')/n
        if op=='install':require(peer.read_bytes()==b,'kit mismatch '+n)
    check(new)
    if op=='install':
        base.verify_card()
        base.match(sd,get_early())
        require('found no problems' in (work/'chkdsk-before.txt').read_text(),'media')
        for filename, marker in [('early-check.txt','RETRO-BOOT-PASS'),('gui.log','GUI-ENGINE-PASS'),('gui.log','GUI-RETURN-PASS')]:
            require(marker in (work/filename).read_text(errors='replace'),marker)
        require((work/'loops.log').read_text(errors='replace').count('ENGINE-EXIT-0')==3,'cores')
        require(not (sd/'RETRO').exists() and not spare.exists() and not before.exists(),'backup exists')
        check(actual)
        before.mkdir()
        spare.mkdir()
        for n,b in actual.items():
            base.store(before/n,b);base.store(spare/n,b)
        for n in ('BOOTLOG.BIN','KERNLOG.BIN'):base.store(before/n,(sd/n).read_bytes())
        require(get(spare)==get(before)==actual,'backup')
        print('BACKUP-PASS',flush=True)
        (sd/'RETRO').mkdir()
        for path in ('NES','SEGA','SNES'):(sd/'ROMS'/path).mkdir(exist_ok=True,parents=True)
        base.store(sd/'RETRO/PLAYER.TGZ',(release/'PLAYER.TGZ').read_bytes())
    if op=='restore-v4z':
        new=get(src)
        for n in names:require(sha(new[n])==base.plan['new'][n],'v4z changed')
        check(new)
        require(all(actual[n] in (new[n],(release/n).read_bytes(),(before/n).read_bytes()) for n in names),'unknown version')
    if op!='check':
        for n,b in new.items():base.store(sd/(n+'.new'),b)
        identity()
        require(get(sd)==actual,'SD changed')
        completed=[]
        try:
            for n in names:
                base.move(sd/(n+'.new'),sd/n)
                completed.append(n)
            require(get(sd)==new,'readback')
            check(get(sd))
        except Exception:
            identity()
            for n in completed:
                tmp=sd/(n+'.rollback')
                base.store(tmp,actual[n]);base.move(tmp,sd/n)
            raise
    identity()
    require(get(sd)==new,'boot readback')
    if op!='restore-v4z':
        require(sha((sd/'RETRO/PLAYER.TGZ').read_bytes())==db['PLAYER.TGZ'],'engine checksum')
        require(all((sd/'ROMS'/n).is_dir() for n in ('NES','SEGA','SNES')),'rom folders')
    for n,b in get(sd).items():print(n,sha(b))
    print('RETRO-CARD-PASS',op)
def get_early():
    return {n:(base.out/n).read_bytes() for n in base.pair}
if __name__=='__main__':main(sys.argv[1])
