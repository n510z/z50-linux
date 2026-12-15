"""Only the recorded v4w card. Keep the old package and backup for rollback."""
from build_v4x import *
from v4_usb import Board
import sys
src=verify(W);dst=verify(DEST)
for d,items,pkg in [(W,src,'APPS4W.BIN'),(DEST,dst,'APPS4X.BIN')]:
    meta=json.loads((d/'boot_info.json').read_text())
    for f in ('WIFI4V.BIN','SURF4V.TGZ',pkg):
        items[f]=sha((d/f).read_bytes())
        demand(items[f]==meta[Path(f).stem+'_sha256'],f)
    image={n:b for n,_,b in records(gzip.decompress((d/'INITRD.GZ').read_bytes()))}
    apps=json.loads(image['etc/z50-desktop/apps-manifest'])
    demand(apps['SHA256']==items[pkg] and pkg.encode() in image['init'],'app hash')
test=(X/'test2.txt').read_text()
demand('BOOT-X-PASS' in test and all(h in test for n,h in dst.items() if n in NAMES),'stage checks')
D='/run/z50-log/'
B=D+'linux-backup-linux3-v4w/'
def check(b,folder,items,suffix=''):
    for n,h in items.items():
        b.check('sha256 '+folder+n+suffix,h,60)
        print('verified',folder+n+suffix,h,flush=True)
def main(op):
    assert op in ['stage','activate']
    change=['SAPP.BIN','INITRD.GZ','Z50.DTB','LNXSTG.BIN']
    demand(verify(BOOT)==verify(W),'local previous')
    if op=='activate':
        smoke='\n'.join(p.read_text() for p in [X/'smoke.txt',X/'aux.txt',X/'retry.txt',X/'multi.txt'] if p.is_file())
        demand(all('PASS '+n+'-x' in smoke for n in ('click','tests','nosd')),'linux tests')
        ramlog=(X/'ramtest.txt').read_text()
        demand('INITRD-X-PASS' in ramlog and dst['INITRD.GZ'] in ramlog and dst['LNXSTG.BIN'] in ramlog,'initrd copy')
        demand(any(all(tag in s for tag in ('stage=init.version v4x','stage=apps.tools','stage=desktop.x11-ready','X11-CHECK-END','MATRIX flat16','203fef4934c30d5dd63ff351c54cd24077a4e11dc4a31578f3e4a4ea75347fc5  /run/color.raw','KEYS-PASS','SPEED-PASS','READER-PASS')) and s.count('CLOSE-PASS')==2 and 'panic:' not in s and 'CLOSE-FAIL' not in s for s in (log.read_text(errors='replace') for log in LAB.glob('click*x.log') if log.stat().st_mtime>=(LAB/'click-x.gz').stat().st_mtime)), 'desktop log')
        for n in ('click','tests','nosd'):
            ram=(DEST/'INITRD.GZ').read_bytes()
            with (LAB/(n+'-x.gz')).open('rb') as f: demand(f.read(len(ram))==ram,'tested image')
        demand('REFILL-PASS' in (X/'bars.txt').read_text() and (X/'bars.txt').read_text().count('OVERLAY-PASS')==5,'grey + overlay')
    with Board() as b:
        b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
        b.check('sh grep " /run/z50-log " /proc/mounts','/dev/mmcblk0p1 /run/z50-log exfat rw,')
        check(b,D,src)
        b.check('sh test ! -e '+D+'ZIMAGE.new && echo UNCHANGED','UNCHANGED')
        if op=='stage':
            b.check('sh cd '+D+' && test ! -e .upload.tmp && test ! -e APPS4X.BIN && '+' && '.join('test ! -e '+n+'.new' for n in NAMES)+' && mkdir '+B+' && cp '+' '.join(src)+' '+B+' && sync && echo SAVED','SAVED',80)
        check(b,B,src)
        if op=='stage':
            b.send(DEST/'APPS4X.BIN',D+'APPS4X.BIN')
            for n in change:b.send(DEST/n,D+n+'.new')
            b.check('sh sync && echo FLUSHED','FLUSHED',60)
        check(b,D,{'APPS4X.BIN':dst['APPS4X.BIN']})
        check(b,D,{n:dst[n] for n in change},'.new')
        if op=='stage':
            print('STAGED-X',flush=True)
        else:
            print(b.check('activate','activated '+', '.join(change),80))
            b.check('sh sync && echo FLUSHED','FLUSHED',60)
            check(b,D,dst)
            for f in DEST.iterdir():
                if f.name not in ['ZIMAGE','SURF4V.TGZ','WIFI4V.BIN']:shutil.copyfile(f,BOOT/f.name)
            demand(verify(BOOT)==verify(DEST) and all(sha((BOOT/n).read_bytes())==h for n,h in dst.items()),'local')
            print('ACTIVE-X')
if __name__=='__main__':main(sys.argv[1])
