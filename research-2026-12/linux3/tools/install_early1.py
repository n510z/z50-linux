"""Z50 test card only. Replace only the two linked loader files."""
import sys,os,ctypes,json,hashlib,shutil
from early1 import *
sd=Path('E:/')
pair=['SAPP.BIN','LNXSTG.BIN']
backup=lab/'before'
extra=sd/'linux-backup-linux3-v4z'
plan=json.loads((root/'runs/v4z/card-20261214-002502/plan.json').read_text())
def verify_card():
    label=ctypes.create_unicode_buffer(256);fs=ctypes.create_unicode_buffer(256);serial=ctypes.c_ulong()
    assert ctypes.windll.kernel32.GetVolumeInformationW(str(sd),label,256,ctypes.byref(serial),None,None,fs,256)
    assert serial.value==plan['volume'] and fs.value.lower()=='exfat' and label.value.strip()=='NIKON Z 50'
    assert (sd/'Z50LINUX/HOME95.IMG').is_file() and (sd/'DCIM').is_dir()
    for name in ['ZIMAGE','INITRD.GZ','Z50.DTB','APPS4Z.BIN','WIFI4V.BIN','SURF4V.TGZ']:
        assert sha((sd/name).read_bytes())==plan['new'][name],name
def store(path,data):
    with path.open('xb') as f:
        f.write(data);f.flush()
        if path.drive.lower()=='e:':os.fsync(f.fileno())
    assert path.read_bytes()==data,path
def move(p,q):
    if not ctypes.windll.kernel32.MoveFileExW(str(p),str(q),9):raise ctypes.WinError()
def match(folder,expected):
    for name in pair:assert (folder/name).read_bytes()==expected[name],name
def run(op):
    if not __debug__:raise RuntimeError('assertions required')
    assert op in ('install','restore','check')
    verify_card()
    st,sp,_=build()
    nxt=dict(zip(pair,[sp,st]))
    prev={n:checked(src/n,plan['new'][n]) for n in pair}
    match(out,nxt)
    if op=='install':
        assert 'EARLY-1-PASS' in (lab/'check.txt').read_text()
        assert 'found no problems' in (lab/'chkdsk-before.txt').read_text()
        assert not any((sd/(n+'.new')).exists() for n in pair)
        match(sd,prev)
        assert not extra.exists()
        backup.mkdir()
        for n in pair+['BOOTLOG.BIN','KERNLOG.BIN']:store(backup/n,(sd/n).read_bytes())
        assert not any((backup/'BOOTLOG.BIN').read_bytes()[392:416])
        extra.mkdir()
        for n in pair:store(extra/n,prev[n])
        match(backup,prev);match(extra,prev)
        print('V4Z-BACKUP-PASS',flush=True)
    elif op=='restore':
        match(backup,prev)
        nxt,prev=prev,{n:(sd/n).read_bytes() for n in pair}
    if op!='check':
        for n in pair:store(sd/(n+'.new'),nxt[n])
        verify_card()
        match(sd,prev)
        active=[]
        try:
            for n in pair:
                move(sd/(n+'.new'),sd/n);active.append(n)
            match(sd,nxt)
            check_stage(*[(sd/n).read_bytes() for n in NAMES])
        except Exception:
            verify_card()
            for n in active:
                p=sd/(n+'.rollback')
                store(p,prev[n]);move(p,sd/n)
            raise
    match(sd,nxt)
    verify_card()
    check_stage(*[(sd/n).read_bytes() for n in NAMES])
    for n in pair:print(n,sha((sd/n).read_bytes()))
    print('CARD-PASS',op)
if __name__=='__main__':run(sys.argv[1])
