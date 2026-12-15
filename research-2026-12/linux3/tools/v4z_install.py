"""v4z from verified v4y. Stage only after the full offline checks."""
from build_v4z import *
from v4_usb import Board
import sys
W,DEST,X=NEW,ZOUT,Z
src=verify(W);dst=verify_z(DEST)
for d,items,pkg in [(W,src,'APPS4Y.BIN'),(DEST,dst,'APPS4Z.BIN')]:
    meta=json.loads((d/'boot_info.json').read_text())
    for f in ('WIFI4V.BIN','SURF4V.TGZ',pkg):
        items[f]=sha((d/f).read_bytes())
        demand(items[f]==meta[Path(f).stem+'_sha256'],f)
    image={n:b for n,_,b in records(gzip.decompress((d/'INITRD.GZ').read_bytes()))}
    apps=json.loads(image['etc/z50-desktop/apps-manifest'])
    demand(apps['SHA256']==items[pkg] and pkg.encode() in image['init'],'app hash')
test=(X/'stage-test.txt').read_text()
demand('BOOT-Z-PASS' in test and all(h in test for n,h in dst.items() if n in NAMES),'stage checks')
D='/run/z50-log/'
B=D+'linux-backup-linux3-v4y/'
def check(b,folder,items,suffix=''):
    for n,h in items.items():
        b.check('sha256 '+folder+n+suffix,h,60)
        print('verified',folder+n+suffix,h,flush=True)
def main(op):
    assert op in ['stage','activate']
    change=['SAPP.BIN','INITRD.GZ','ZIMAGE','Z50.DTB','LNXSTG.BIN']
    demand(verify(BOOT)==verify(W),'local previous')
    if op in ('stage','activate'):
        for kind,need in [('click',['stage=init.version v4z','stage=apps.tools','stage=desktop.x11-ready','SPEED-PASS','READER-PASS','KEYS-PASS','MATRIX flat16','203fef4934c30d5dd63ff351c54cd24077a4e11dc4a31578f3e4a4ea75347fc5  /run/color.raw','X11-CHECK-END']),('tests',['--- PASS: TestPanelLateCompletion','--- PASS: TestPanelRestartHeld','ARM-PASS','WIFI-PACKAGE-PASS']),('nosd',['stage=sd.device-timeout','stage=desktop.failed','NO-SD-END'])]:
            init=(DEST/'INITRD.GZ').read_bytes()
            gz=LAB/(kind+'-z.gz')
            with gz.open('rb') as fp:demand(fp.read(len(init))==init,kind+' image')
            log=LAB/(kind+'-z.log')
            text=log.read_text(errors='replace')
            demand(log.stat().st_mtime>=gz.stat().st_mtime and all(t in text for t in need) and not any(t in text for t in ['CLOSE-FAIL','panic:','--- FAIL','ARM-FAIL','PROBE-FAIL','input-fallback']),kind+' log')
            if kind=='click':demand(text.count('CLOSE-PASS')==2,'close')
        demand((LAB/'uImage-z').read_bytes()[64:]==(DEST/'ZIMAGE').read_bytes(),'kernel')
    ramlog=(X/'ramtest.txt').read_text()
    demand('INITRD-X-PASS' in ramlog and dst['INITRD.GZ'] in ramlog and dst['LNXSTG.BIN'] in ramlog,'initrd copy')
    with Board() as b:
        b.check('sh dmesg | grep init.version','stage=init.version v4y')
        b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
        b.check('sh grep " /run/z50-log " /proc/mounts','/dev/mmcblk0p1 /run/z50-log exfat rw,')
        check(b,D,src)
        if op=='stage':
            b.check('sh cd '+D+' && test ! -e .upload.tmp && '+' && '.join('test ! -e '+n+'.new' for n in NAMES)+' && mkdir '+B+' && cp '+' '.join(src)+' '+B+' && sync && echo SAVED','SAVED',80)
        check(b,B,src)
        if op=='stage':
            b.check('sh cd '+D+' && test ! -e .upload.tmp && test ! -e APPS4Z.BIN && echo CLEAR','CLEAR')
            b.send(DEST/'APPS4Z.BIN',D+'APPS4Z.BIN')
            for n in change:b.send(DEST/n,D+n+'.new')
            b.check('sh sync && echo FLUSHED','FLUSHED',60)
        check(b,D,{'APPS4Z.BIN':dst['APPS4Z.BIN']})
        check(b,D,{n:dst[n] for n in change},'.new')
        if op!='activate':
            print('STAGED-Z',flush=True)
        else:
            b.check('sh ! pidof movie && ! pidof z50play4k && echo IDLE','IDLE')
            print(b.check('activate','activated '+', '.join(change),80))
            b.check('sh sync && echo FLUSHED','FLUSHED',60)
            check(b,D,dst)
            old=BOOT/'backup-v4y'
            old.mkdir(exist_ok=True)
            for f in (*src, 'boot_info.json','board-linux3.dts','kernel-linux3.config','System.map','SAPP_BASE.BIN','LNXSTG_BASE.BIN'):
                if (BOOT/f).is_file() and not (old/f).exists():shutil.copyfile(BOOT/f,old/f)
            for f in DEST.iterdir():
                if f.name not in ['SURF4V.TGZ','WIFI4V.BIN']:shutil.copyfile(f,BOOT/f.name)
            demand(verify_z(BOOT)==verify_z(DEST) and all(sha((BOOT/n).read_bytes())==h for n,h in dst.items()),'local')
            print('ACTIVE-Z')
if __name__=='__main__':main(sys.argv[1])
