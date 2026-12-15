"""Install the exact tested v4u bundle over COM3 on the recorded v4t SR64G."""
from build_v4 import *
from v4_usb import Board
from v4_sdr50 import parse
import sys,shutil
T=LAB.parent/'v4u'
S=T/'before'/'release'
D='/run/z50-log/'
B=D+'linux-backup-linux3-v4t/'
def check(b,folder,hashes,suffix=''):
    for n,h in hashes.items():
        path=folder+n+suffix
        b.check('sha256 '+path,h,80)
        print('verified',path,h,flush=True)
def main(action):
    before=verify(S)
    target=verify(OUT)
    demand(before['ZIMAGE']==target['ZIMAGE'] and before['INITRD.GZ'].startswith('133d3c1d5881358b'),'source build')
    stage=(T/'stage.txt').read_text()
    demand(stage.count('PREKERNEL-CRC-LOG-PASS')==2 and 'STAGE-PASS' in stage and 'HS-PASS' in stage and all(h in stage for h in target.values()),'stage')
    props=parse((OUT/'Z50.DTB').read_bytes())
    ref=parse((S/'Z50.DTB').read_bytes())
    demand([k for k in ref if props.get(k)!=ref[k]]==['/chosen/linux,initrd-end'] and props.keys()==ref.keys(),'DTB')
    staged={n:h for n,h in target.items() if h!=before[n]}
    demand(set(staged)==set(NAMES)-{'ZIMAGE'},'stage set')
    if action=='activate':
        for kind,tags in [('tests-u',['ARM-PASS']),('nosd-u',['stage=sd.device-timeout','stage=desktop.failed','NO-SD-END']),('click-u',['stage=init.version v4u','stage=desktop.x11-ready','stage=v4.input uptime','X11-CHECK-END','KEYS-PASS','READER-PASS','SPEED-PASS','CLOSE-PASS'])]:
            log=(LAB/(kind+'.log')).read_text(errors='replace')
            demand(all(t in log for t in tags) and 'panic:' not in log and 'CLOSE-FAIL' not in log and 'input-fallback' not in log,kind)
            demand((LAB/(kind+'.gz')).read_bytes().startswith((OUT/'INITRD.GZ').read_bytes()),'tested initrd')
        demand((LAB/'uImage').read_bytes()[64:]==(OUT/'ZIMAGE').read_bytes(),'tested kernel')
    with Board() as b:
        b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
        b.check('sh grep " /run/z50-log " /proc/mounts','/dev/mmcblk0p1 /run/z50-log exfat rw,')
        check(b,D,before)
        b.check('sh test ! -e '+D+'ZIMAGE.new && echo UNCHANGED','UNCHANGED')
        if action=='stage':
            b.check('sh cd '+D+' && test ! -e .upload.tmp && '+' && '.join('test ! -e '+n+'.new' for n in NAMES)+' && mkdir '+B+' && cp '+' '.join(NAMES)+' '+B+' && sync && echo SAVED','SAVED',80)
        check(b,B,before)
        if action=='stage':
            for n in ('INITRD.GZ','SAPP.BIN','Z50.DTB','LNXSTG.BIN'):
                b.send(OUT/n,D+n+'.new')
            b.check('sh sync && echo FLUSHED','FLUSHED',80)
        check(b,D,staged,'.new')
        if action=='activate':
            print(b.check('activate','activated SAPP.BIN, INITRD.GZ, Z50.DTB, LNXSTG.BIN',80))
            b.check('sh sync && echo FLUSHED','FLUSHED',80)
            check(b,D,target)
            for p in OUT.iterdir():
                if p.name!='ZIMAGE':shutil.copyfile(p,BOOT/p.name)
            demand(verify(BOOT)==target,'local')
            print('V4U-VERIFIED',flush=True)
if __name__=='__main__':
    demand(sys.argv[1:] in (['stage'],['activate']),'stage or activate')
    main(sys.argv[1])
