"""Finish verified v3d to v4 on this SR64G, keeping both rollback sets."""
from v4_install import *
from v4_sdr50 import DEST,parse
import base64
HS=D+'linux-backup-linux3-v4-hs/'
def finish(b,mode):
    normal=verify(OUT)
    pilot=verify(DEST)
    demand(pilot['ZIMAGE']==normal['ZIMAGE'] and pilot['INITRD.GZ']==normal['INITRD.GZ'],'common payload')
    demand('SR64G' in b.cmd('sh cat /sys/block/mmcblk0/device/name'),'SR64G')
    for n in NAMES:
        orig=sha((OLD/n).read_bytes())
        digest(b,D,n,orig)
        digest(b,B,n,orig)
    if mode=='stage':
        prev=json.loads((LAB/'rc1.json').read_text())
        for n in NAMES:
            tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(n,Path(n).stem)
            digest(b,D,n+'.new',prev[tag+'_sha256'])
        demand(prev['INITRD_sha256']!=pilot['INITRD.GZ'],'RC1')
        b.check('sh mkdir '+HS+' && echo CREATED','CREATED')
        for n in NAMES[1:]:
            b.send(OUT/n,D+n+'.new')
        for n in NAMES:
            digest(b,D,n+'.new',normal[n])
            b.check('sh cp '+D+n+'.new '+HS+n+' && echo COPIED','COPIED')
        for n in NAMES:
            if pilot[n]!=normal[n]:b.send(DEST/n,D+n+'.new')
        b.check('sh sync && echo FLUSHED','FLUSHED')
    for n in NAMES:
        digest(b,HS,n,normal[n])
        digest(b,D,n+'.new',pilot[n])
    if mode!='activate':return
    test=(LAB/'tests.log').read_text(errors='replace')
    live=(LAB/'live.log').read_text(errors='replace')
    demand('ARM-PASS' in test and '--- FAIL' not in test and '--- PASS: TestUHSSamples' in test,'ARM tests')
    demand(all(x in live for x in ['stage=init.version v4','X11-CHECK-END','x:217 y:159','desktop.x11-ready','v4.files-ready','v4.settings-ready','v4.input uptime']) and 'input-fallback' not in live,'QEMU')
    demand((LAB/'live.gz').read_bytes().startswith((DEST/'INITRD.GZ').read_bytes()) and (LAB/'uImage').read_bytes()[64:]==(DEST/'ZIMAGE').read_bytes(),'tested bundle')
    print(b.check('activate','activated SAPP.BIN, INITRD.GZ, ZIMAGE, Z50.DTB, LNXSTG.BIN',60),flush=True)
    b.check('sh sync && echo FLUSHED','FLUSHED')
    for n in NAMES:digest(b,D,n,pilot[n])
    for folder,dst in ((OUT,BOOT/'backup-v4-hs'),(DEST,BOOT)):
        dst.mkdir(exist_ok=True)
        for f in folder.iterdir():shutil.copyfile(f,dst/f.name)
        demand(verify(dst)==verify(folder),'workspace')
    print('V4-SDR50-VERIFIED')
if __name__=='__main__':
    demand(sys.argv[1] in ('stage','activate'),'mode')
    with Board() as board:finish(board,sys.argv[1])
