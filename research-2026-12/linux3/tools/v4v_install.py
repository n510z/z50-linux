"""Install the exact tested v4v bundle over COM3 on the recorded v4u SR64G."""
from build_v4 import *
from v4_usb import Board
from v4_sdr50 import parse
import sys,shutil
T=LAB.parent/'v4v'
S=T/'before'/'release'
D='/run/z50-log/'
B=D+'linux-backup-linux3-v4u/'
def check(b,folder,hashes,suffix=''):
    for n,h in hashes.items():
        path=folder+n+suffix
        b.check('sha256 '+path,h,80)
        print('verified',path,h,flush=True)
def main(action):
    before=verify(S)
    target=verify(OUT)
    demand(before['ZIMAGE']==target['ZIMAGE'] and before['INITRD.GZ'].startswith('3ba593e864d7dc4a'),'source build')
    stage=(T/'stage.txt').read_text()
    demand(stage.count('PREKERNEL-CRC-LOG-PASS')==2 and 'STAGE-PASS' in stage and 'HS-PASS' in stage and all(h in stage for h in target.values()),'stage')
    props=parse((OUT/'Z50.DTB').read_bytes())
    ref=parse((S/'Z50.DTB').read_bytes())
    demand([k for k in ref if props.get(k)!=ref[k]]==['/chosen/linux,initrd-end'] and props.keys()==ref.keys(),'DTB')
    staged={n:h for n,h in target.items() if h!=before[n]}
    demand(set(staged)==set(NAMES)-{'ZIMAGE'},'stage set')
    if action=='activate':
        for kind,tags in [('tests-v',['ARM-PASS','WIFI-PACKAGE-PASS']),('nosd-v',['stage=sd.device-timeout','stage=desktop.failed','NO-SD-END']),('click-v',['stage=init.version v4v','stage=desktop.browser-ready','stage=desktop.x11-ready','stage=v4.input uptime','X11-CHECK-END','KEYS-PASS','READER-PASS','SPEED-PASS','CLOSE-PASS'])]:
            log=(LAB/(kind+'.log')).read_text(errors='replace')
            demand(all(t in log for t in tags) and 'panic:' not in log and 'CLOSE-FAIL' not in log and 'input-fallback' not in log,kind)
            demand((LAB/(kind+'.gz')).read_bytes().startswith((OUT/'INITRD.GZ').read_bytes()),'tested initrd')
        demand((LAB/'uImage').read_bytes()[64:]==(OUT/'ZIMAGE').read_bytes(),'tested kernel')
    package="WIFI4V.BIN"
    digest=sha((OUT/package).read_bytes())
    demand(digest=="e732c5fcb8c5bc5c5ad892e98b9f7271b3fe017abe216de5782ec33989949cdd","wifi hash")
    image={n:b for n,h,b in records(gzip.decompress((OUT/"INITRD.GZ").read_bytes()))}
    demand(json.loads(image["etc/z50-desktop/wifi-manifest"])["SHA256"]==digest,"wifi manifest")
    extra={"SURF4V.TGZ":"4fb8d52310db970c88fc7214c92de69ab1724ab37356c6188cb74c775c4ec475",package:digest}
    demand(all(sha((OUT/n).read_bytes())==h for n,h in extra.items()),"extra")
    with Board() as b:
        b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
        b.check('sh grep " /run/z50-log " /proc/mounts','/dev/mmcblk0p1 /run/z50-log exfat rw,')
        check(b,D,before)
        b.check('sh test ! -e '+D+'ZIMAGE.new && echo UNCHANGED','UNCHANGED')
        if action=='stage':
            b.check('sh cd '+D+' && test ! -e .upload.tmp && '+' && '.join('test ! -e '+n+'.new' for n in NAMES)+' && mkdir '+B+' && cp '+' '.join(NAMES)+' '+B+' && sync && echo SAVED','SAVED',80)
        check(b,B,before)
        if action=='stage':
            for n in extra:
                b.check("sh test ! -e "+D+n+" && echo FREE","FREE")
                b.send(OUT/n,D+n)
            for n in ('INITRD.GZ','SAPP.BIN','Z50.DTB','LNXSTG.BIN'):
                b.send(OUT/n,D+n+'.new')
            b.check('sh sync && echo FLUSHED','FLUSHED',80)
        check(b,D,extra)
        check(b,D,staged,'.new')
        if action=='activate':
            print(b.check('activate','activated SAPP.BIN, INITRD.GZ, Z50.DTB, LNXSTG.BIN',80))
            b.check('sh sync && echo FLUSHED','FLUSHED',80)
            check(b,D,target)
            check(b,D,extra)
            for p in OUT.iterdir():
                if p.name!='ZIMAGE':shutil.copyfile(p,BOOT/p.name)
            demand(verify(BOOT)==target and all(sha((BOOT/n).read_bytes())==h for n,h in extra.items()),'local')
            print('V4V-VERIFIED',flush=True)
if __name__=='__main__':
    demand(sys.argv[1:] in (['stage'],['activate']),'stage or activate')
    main(sys.argv[1])
