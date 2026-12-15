"""Z50-specific v3d -> v4. Staging and activation are separate commands."""
from build_v4 import *
from v4_usb import Board
import sys,shutil
D='/run/z50-log/'
B=D+'linux-backup-linux3-v3d/'
def digest(board,folder,n,h):
    ans=board.cmd('sha256 '+folder+n,70)
    if h not in ans:raise ValueError((folder+n,ans))
    print('checked',folder+n,h,flush=True)
def task(board,action):
    demand('SR64G' in board.cmd('sh cat /sys/block/mmcblk0/device/name'),'card')
    orig={n:sha((OLD/n).read_bytes()) for n in NAMES}
    candidate=verify(OUT)
    for n in NAMES:digest(board,D,n,orig[n])
    if action=='stage':
        board.check("sh cd "+D+" && test ! -e .upload.tmp && test ! -e ZIMAGE.new && test ! -e INITRD.GZ.new && test ! -e Z50.DTB.new && test ! -e SAPP.BIN.new && test ! -e LNXSTG.BIN.new && echo CLEAN","CLEAN")
        board.check('sh cd '+D+' && mkdir '+B+' && cp '+' '.join(NAMES)+' '+B+' && sync && echo SAVED','SAVED',60)
    for n in NAMES:digest(board,B,n,orig[n])
    if action=='stage':
        # Identical image except for three ARM immediates. Modify only the staging copy.
        board.check('sh cp '+B+'ZIMAGE '+D+'ZIMAGE.new && echo COPIED','COPIED')
        data=(OUT/'ZIMAGE').read_bytes()
        for off in [0x5ec09c,0x5ec0b0,0x5ec0c4]:
            b=base64.b64encode(data[off:off+4]).decode()
            board.check(f'sh echo {b} | base64 -d | dd of={D}ZIMAGE.new bs=1 seek={off} conv=notrunc && echo PATCHED','PATCHED')
        digest(board,D,'ZIMAGE.new',candidate['ZIMAGE'])
        for n in NAMES[1:]:board.send(OUT/n,D+n+'.new')
    board.cmd('sh sync')
    for n in NAMES:digest(board,D,n+'.new',candidate[n])
    if action!='activate':return
    test=(LAB/'tests.log').read_text(errors='replace')
    live=(LAB/'live.log').read_text(errors='replace')
    demand('ARM-PASS' in test and '--- FAIL' not in test,'tests')
    demand(all(x in live for x in ['X11-CHECK-END','x:217 y:159','desktop.x11-ready','v4.files-ready','v4.settings-ready','v4.input uptime']) and 'input-fallback' not in live,'QEMU')
    demand((LAB/'live.gz').read_bytes().startswith((OUT/'INITRD.GZ').read_bytes()) and (LAB/'uImage').read_bytes()[64:]==(OUT/'ZIMAGE').read_bytes(),'tested bundle')
    print(board.check('activate','activated SAPP.BIN, INITRD.GZ, ZIMAGE, Z50.DTB, LNXSTG.BIN',60),flush=True)
    board.check('sh sync && echo FLUSHED','FLUSHED')
    for n in NAMES:digest(board,D,n,candidate[n])
    for f in OUT.iterdir():shutil.copyfile(f,BOOT/f.name)
    demand(verify(BOOT)==candidate,'workspace')
    print('V4-VERIFIED')
if __name__=='__main__':
    import base64
    demand(sys.argv[1] in ('stage','activate'),'mode')
    with Board() as board:task(board,sys.argv[1])
