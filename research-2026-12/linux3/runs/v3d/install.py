"""One-time, card-specific v3c -> v3d installation. Run from linux3."""
import os,sys,gzip,hashlib,json,ctypes,shutil
from pathlib import Path
sys.path.insert(0,'tools')
from build_v3d import records,check_init,verify
lab=Path('runs/v3d')
old=lab/'original'
src=lab/'release'
card=Path('E:/')
boot=Path('boot')
def demand(test,msg):
 if not test: raise ValueError(msg)
def digest(f):
 with f.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()
def copy_verified(f,path):
 with f.open('rb') as inp,path.open('xb') as out:
  shutil.copyfileobj(inp,out,1<<20)
  out.flush()
  os.fsync(out.fileno())
 demand(digest(f)==digest(path),str(path))
def identify():
 sn=ctypes.c_ulong()
 ok=ctypes.windll.kernel32.GetVolumeInformationW('E:\\',None,0,ctypes.byref(sn),None,None,None,0)
 demand(ok and sn.value==0x4E2A78A5,'card changed')
identify()
for path in ['tests-final','bad','final']:
 log=(lab/(path+'.log')).read_text()
 demand(('ARM-PASS' in log and '--- FAIL' not in log) if path=='tests-final' else ('X11-CHECK-END' in log and 'x:217 y:159' in log and 'desktop.x11-ready' in log),path)
verify(src)
verify(card)
verify(card/'linux-backup-linux3-v2')
verify(boot)
files={n:b for n,_,b in records(gzip.decompress((src/'INITRD.GZ').read_bytes()))}
check_init(files['init'])
demand(files['init']==Path('initrd-src/init').read_bytes(),'init')
demand((src/'INITRD.GZ').read_bytes()==(lab/'final.gz').read_bytes()[:(src/'INITRD.GZ').stat().st_size],"untested release")
for n,_,b in records(gzip.decompress((old/'INITRD.GZ').read_bytes())):
 if n=='init':
  demand(b==(lab/'init-v3c').read_bytes(),'v3c mismatch')
  try:check_init(b)
  except ValueError as err:print('correctly rejected v3c:',err)
  else:raise ValueError('expected stub rejection')
for line in (old/'SHA256.txt').read_text(encoding='utf-8-sig').splitlines():
 expected,f=line.split()
 demand(digest(card/f)==expected.lower()==digest(old/f),f)
print('Source card matches backup')
for tag,f in [('image','DESK3D.SFS'),('media','MEDIA3D.SFS')]:
 base='etc/z50-desktop/'+tag+'.'
 data=(src/f).read_bytes()
 demand(not (card/f).exists() and not (boot/f).exists(),f)
 demand(hashlib.sha256(data).hexdigest().encode()==files[base+'sha256'] and len(data)==int(files[base+'bytes']),f)
 demand(b''.join(hashlib.sha256(data[i:i+1048576]).digest() for i in range(0,len(data),1048576))==files[base+'blocks'],f)
for name,want in [('HOME95.IMG','4d485aded111dfa1ce05149b31a1afac7e3a31ae186fedbe2b23da6cd479028c'),('BTSTORE.IMG','87f49d8e4aec54847a49a0a703200437b4d4c4672145cc89d6756bc5162fd12b')]:
 demand(digest(lab/name)==want,name)
files=['DESK3D.SFS','MEDIA3D.SFS','Z50LINUX/HOME95.IMG','Z50LINUX/BTSTORE.IMG','INITRD.GZ','Z50.DTB','LNXSTG.BIN','SAPP.BIN']
source=lambda f:lab/Path(f).name if '/' in f else src/f
temp=lambda f:(card/f).with_suffix('.V3DNEW')
for f in files:
 identify()
 copy_verified(source(f),temp(f))
 print("STAGED",f,digest(temp(f)))
bk=lab/'boot-before'
bk.mkdir(exist_ok=True)
for f in src.iterdir():
 dest=boot/f.name
 if dest.exists(): copy_verified(dest,bk/f.name)
 copy_verified(f,boot/(f.name+'.v3dnew'))
for f in src.iterdir():os.replace(boot/(f.name+'.v3dnew'),boot/f.name)
verify(boot)
print("LOCAL VERIFIED")
changed=[]
try:
 identify()
 for f in files:
  os.replace(temp(f),card/f)
  changed.append(f)
 for f in files+['ZIMAGE']:
  sha=digest(card/f)
  demand(sha==digest(source(f) if f!='ZIMAGE' else boot/f),f)
  print('SD READBACK',sha,f)
 verify(card)
 print('V3D-INSTALLED')
except Exception:
 identify()
 for f in changed:
  if (old/f).exists():
   copy_verified(old/f,temp(f))
   os.replace(temp(f),card/f)
 raise
