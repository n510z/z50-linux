from pathlib import Path
import hashlib,json,shutil,os,sys
from datetime import datetime
root=Path("Z:/proshivka")
ui=Path("C:/tmp/z50-linux2-work/LC/kit-r103-ui-7")
built=Path("C:/tmp/z50-h264-build/combined-r103-drain8")
kit=root/"линукс/out/r103-ui-drain8"
card=Path("E:/")
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def verify(p,spec):
    if p.stat().st_size!=spec["bytes"] or sha(p)!=spec["sha256"]:raise RuntimeError("Hash mismatch: "+str(p))
def dump(p,obj):
    p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
u=json.loads((ui/"manifest.json").read_text())["card_root"]
b=json.loads((built/"manifest.json").read_text())["card_root"]
names={**u,**b}
kit.mkdir(parents=True,exist_ok=True)
for n,s in names.items():
    src=(built if n in b else ui)/n
    verify(src,s)
    dest=kit/n
    if not dest.exists():shutil.copyfile(src,dest)
    verify(dest,s)
shutil.copyfile(built/"board.dts",kit/"board.dts")
dump(kit/"manifest.json",dict(kit="r103-ui-drain8",desktop="r103-ui-7",kernel="h264-linux-drain8",card_root=names))
print("KIT VERIFIED",len(names),flush=True)
old=root/"линукс/out/h264-linux-drain8"
prev=json.loads((old/"manifest.json").read_text())["card_root"]
if list(card.glob("*.new")) or {p.name.upper() for p in card.glob("SAPP*.BIN")}!={"SAPP.BIN"}: raise RuntimeError("Conflicting staged boot files")
for n,s in prev.items():verify(card/n,s)
if sha(card/"H264TEST/HC06TEST.264")!="84e9d5c4d7d497dc21b7e754a8a51f7f649dda6d96e37986603935a59cd2275b": raise RuntimeError("Wrong camera card")
if sha(card/"H09TABLE.BIN")!=sha(root/"линукс/out/h264-stock-trace/stock-run10/H09TABLE.BIN"): raise RuntimeError("Wrong decoder table")
logs={"BOOTLOG.BIN","KERNLOG.BIN"}
for n in logs:
    if (card/n).stat().st_size < names[n]["bytes"]: raise RuntimeError("Existing log too small: "+n)
ordered=["DESK93.SFS","YT101.ZIP","MEDIA93.SFS","ZIMAGE","Z50.DTB","INITRD.GZ","LNXSTG.BIN","SAPP.BIN"]
changes=[n for n in ordered if not (card/n).exists() or sha(card/n)!=names[n]["sha256"]]
backup=card/("linux-backup-r103-"+datetime.now().strftime("%Y%m%d-%H%M%S"))
stage=backup/"pending"
if shutil.disk_usage(card).free<sum(names[n]["bytes"]+((card/n).stat().st_size if (card/n).exists() else 0) for n in changes)+1048576:raise RuntimeError("Not enough free space")
stage.mkdir(parents=True,exist_ok=False)
absent=[]
for n in changes:
    if (card/n).exists():
        shutil.copyfile(card/n,backup/n)
        if sha(card/n)!=sha(backup/n):raise RuntimeError("Backup mismatch "+n)
    else:absent.append(n)
    with (kit/n).open("rb") as src,(stage/n).open("xb") as dst:
        shutil.copyfileobj(src,dst,1<<20)
        dst.flush();os.fsync(dst.fileno())
    verify(stage/n,names[n])
dump(backup/"restore.json",dict(replaced=[n for n in changes if n not in absent],added=absent))
activated=[]
try:
    for n in changes:
        (stage/n).replace(card/n)
        activated.append(n)
    for n in ordered:verify(card/n,names[n])
except Exception:
    for n in reversed(activated):
        if n in absent:(card/n).replace(stage/n)
        else:shutil.copyfile(backup/n,card/n)
    raise
stage.rmdir()
receipt=dict(changed=changes,verified_active={n:sha(card/n) for n in ordered},preserved_existing_logs=sorted(logs),backup=backup.name)
dump(kit/"card-install.json",receipt)
print(json.dumps(receipt,indent=2))
