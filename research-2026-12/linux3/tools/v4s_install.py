"""One-time v4r SDR50 -> v4s HS migration, pinned to the lab SR64G."""
import os,sys,ctypes
from build_v4 import *
from v4_sdr50 import parse
card=Path('E:/')
logs=LAB.parent/'v4s'
before=logs/'before'
def require_card():
    sn=ctypes.c_ulong()
    demand(ctypes.windll.kernel32.GetVolumeInformationW("E:/",None,0,ctypes.byref(sn),None,None,None,0) and sn.value==0x4E2A78A5,"wrong card")
def checked(src):
    info=json.loads((src/'boot_info.json').read_text())
    hashes=verify(src)
    for n,h in hashes.items():
        tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(n,Path(n).stem)
        demand(info[tag+'_sha256']==h,n)
    return hashes
def match(src,names):
    for n in names:
        demand((src/n).read_bytes()==(before/n).read_bytes(),'unexpected active '+str(src/n))
def migrate(apply):
    require_card()
    orig=checked(before)
    demand('SD-FILES-PASS' in (logs/'baseline.txt').read_text(),'missing SFS check')
    for name in ['DESK3D.SFS','MEDIA3D.SFS']:
        demand((card/name).stat().st_size==json.loads((before/'boot_info.json').read_text())[Path(name).stem+'_bytes'],name)
    extra=['SAPP_BASE.BIN','LNXSTG_BASE.BIN','board-linux3.dts','boot_info.json']
    for n in NAMES+extra:
        demand((BOOT/n).read_bytes() in [(before/n).read_bytes(),(OUT/n).read_bytes()],'workspace '+n)
    match(card,NAMES)
    for profile in ['v4-hs','v3d']:
        for n in NAMES:
            demand((card/('linux-backup-linux3-'+profile)/n).read_bytes()==(BOOT/('backup-'+profile)/n).read_bytes(),'rollback '+profile+' '+n)
    print('ROLLBACK-PASS',flush=True)
    expected=checked(OUT)
    demand(json.loads((OUT/'boot_info.json').read_text())['version']=='v4s','wrong release')
    d=parse((OUT/'Z50.DTB').read_bytes())
    demand(b'z50.uhstest' not in d['/chosen/bootargs'] and '/z50-sd/mmc@2a100000/no-1-8-v' in d,'unsafe profile')
    demand(d['/z50-sd/mmc@2a100000/max-frequency']==struct.pack('>I',50000000),'clock')
    ref=parse((BOOT/'backup-v4-hs'/'Z50.DTB').read_bytes())
    demand({k for k in d.keys()|ref.keys() if d.get(k)!=ref.get(k)} <= {'/chosen/linux,initrd-end'},'unexpected HS DTB changes')
    demand(expected['ZIMAGE']==orig['ZIMAGE'],'kernel')
    demand('STAGE-PASS' in (logs/'build.txt').read_text(),'build test')
    initrd=(OUT/'INITRD.GZ').read_bytes()
    demand((LAB/'uImage').read_bytes()[64:]==(OUT/'ZIMAGE').read_bytes(),'tested kernel')
    for case in ('tests-s','nosd-s','click-s'):
        demand((LAB/(case+'.gz')).read_bytes().startswith(initrd),case+' tested initrd')
        demand('PASS '+case in (logs/'smoke.txt').read_text(),case+' result')
    clicks=(LAB/'click-s.log').read_text(errors='replace')
    demand(all(tag in clicks for tag in ('stage=init.version v4s','desktop.home-persistent','stage=desktop.x11-ready','stage=v4.input uptime','x:217 y:159','SPEED-PASS','X11-CHECK-END')) and clicks.count('CLOSE-PASS')==2 and 'input-fallback' not in clicks,'desktop smoke check')
    demand('ARM-PASS' in (LAB/'tests-s.log').read_text(errors='replace'),'ARM')
    absent=(LAB/'nosd-s.log').read_text(errors='replace')
    demand(absent.index('stage=sd.device-timeout')<absent.index('stage=desktop.failed')<absent.index('NO-SD-END'),'SD timeout')
    print('MIGRATION-READY',expected,flush=True)
    if not apply:return
    order=['SAPP.BIN','INITRD.GZ','Z50.DTB','LNXSTG.BIN']
    for target,names in [(BOOT,extra+order),(card,order)]:
        require_card()
        for n in names:
            tmp=target/(n+'.v4s')
            data=(OUT/n).read_bytes()
            if target==BOOT and tmp.exists():
                demand(tmp.read_bytes()==data,'stale temporary '+n)
                continue
            with tmp.open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            demand(tmp.read_bytes()==data,n)
        if target==card:match(target,NAMES)
        for n in names:
            tmp=target/(n+'.v4s')
            if target==BOOT and (target/n).read_bytes()==tmp.read_bytes():
                tmp.unlink()
                continue
            try:
                os.replace(tmp,target/n)
            except PermissionError:
                if target!=BOOT:raise
                # VMware shared folders can refuse replace of an existing file.
                demand((target/n).read_bytes()==(before/n).read_bytes(),n)
                data=tmp.read_bytes()
                with (target/n).open('wb') as f:
                    f.write(data)
                    f.flush()
                    os.fsync(f.fileno())
                demand((target/n).read_bytes()==data,n)
                tmp.unlink()
            print('installed',target/n,flush=True)
        demand(verify(target)==expected,'readback '+str(target))
    print('MIGRATION-PASS')
if __name__=='__main__':
    demand(sys.argv[1:] in ([],['--apply']),'usage: v4s_install.py [--apply]')
    migrate(bool(sys.argv[1:]))
