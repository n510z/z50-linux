"""Compare archived Z50 HC09 and HC10 observer rows with the four 64 MiB stream slices."""
from pathlib import Path
import sys,hashlib,json,struct
sys.path.insert(0,"../линукс/nka")
import h264_trace as trace
base=Path("../линукс/out/h264-stock-trace")
ref=json.loads((base/"stock-run05/input-reference.json").read_text())
print(ref)
for num in (10,11):
    folder=base/f"stock-run{num}"
    report=json.loads((folder/"report.json").read_text())
    rows=[]
    for part in [folder/f"HC{num-1:02}.BIN"]+sorted(folder.glob(f"H{num-1:02}P*.BIN")):
        rows+=trace.unpack(part.read_bytes())[2]
    assert len(rows)==report['samples']
    print(folder.name,report['source_movie'],len(rows),'rows')
    last=None
    for r in rows:
        if r[173]!=1: continue
        pair=[]
        for b in range(2):
            raw=struct.pack("<40I",*r[174+40*b:214+40*b])
            h=hashlib.sha256(raw).hexdigest()
            pair.append(ref["bank_signatures"].index(h) if h in ref["bank_signatures"] else 'unknown-'+h[:5])
        if last!=pair:
            frames=report["matching_frames"].get(hashlib.sha256(struct.pack("<32I",*r[140:172])).hexdigest(),[])
            print(r[0],"ms, frames",frames,"banks",pair,"PD",hex(r[302]),"client",hex(r[69]))
            last=pair
