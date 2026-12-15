"""Offline analysis, no device connection. Does not execute register writes."""
from pathlib import Path
import hashlib,json,struct,collections
base=Path(__file__).resolve().parents[2]
folder=base/'linux3/runs/live27'
raw=(folder/'codec-460f197ccc57.bin').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='460f197ccc57f685cdd731082ecd4a7bdc2202094b3bfcb82caf209e906ec56d'
with (base/'emulator/firmware/extracted/z50-eg-stock.bin').open('rb') as f:
    f.seek(0x10632dd0-0x10020000)
    offsets=struct.unpack('<57I',f.read(57*4))
counts=collections.Counter()
tables=[]
for i,start in enumerate(offsets):
    if start+5>len(raw):break
    kind,value,n=struct.unpack_from('<BHH',raw,start)
    assert kind==240 and value==65535 and start+5+n*5<=min(len(raw),offsets[i+1]),(i,start,n)
    ops=[]
    for k in range(n):
        op,r,v=struct.unpack_from('<BHH',raw,start+5+k*5)
        counts[op>>4]+=1
        ops.append([op,r,v])
    tables.append(ops)
assert tables[0][0]==[0,15,0x6243]
print('complete tables',len(tables),'opcodes by top nibble',dict(counts))
samples=[json.loads(x) for x in (folder/'play/audio.jsonl').read_bytes().splitlines()]
playing=[x for x in samples if (x['driver'][16]>>8)&255==3]
print('samples',len(samples),'state 3',len(playing),'volume',sorted({x['driver'][11]>>8&255 for x in playing}))
print('ring',set(tuple(x['buffers'][63:68]) for x in playing))
print('channel evidence', (folder/'channel.txt').read_text()[:13])
print('tables touching codec power 0x19/1a or speaker level 0x28/29')
for i,ops in enumerate(tables):
    matches=['%04x=%04x'%(r,v) for op,r,v in ops if op==0 and r in (25,26,40,41)]
    if matches: print(i,*matches)
(folder/'tables27.json').write_text(json.dumps(tables))
