"""Offline, local-only confirmation of S70R T-Kernel tick and task times."""
from pathlib import Path
from hashlib import sha256
import json, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM

root=Path(__file__).resolve().parents[2]
d=root/'linux3/runs/audio30'
rom=(root/'emulator/firmware/extracted/z50-eg-stock.bin').read_bytes()
assert sha256(rom).hexdigest()=='57e834fac8f921c18c99abe0b1469edbaca71cb1957794bb9f138bd223d30fc1'
def u(a):return struct.unpack_from('<I',rom,a-0x10020000)[0]
assert u(0x100370b0+8-0x270)==0xc18fffe8
assert u(0x10037074+8+0x22c)==0xc2974654
cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
asm=[]
for a,b in [(0x10037070,0x10037128),(0x1003d45c,0x1003d480)]:
    asm.extend(f'{i.address:x} {i.mnemonic} {i.op_str}' for i in cs.disasm(rom[a-0x10020000:b-0x10020000],a))
assert '100370f4 strgt r0, [r4, #0xac]' in asm and '100370f8 strle r0, [r4, #0xb0]' in asm
(d/'task-tick31.asm').write_text('\n'.join(asm)+'\n',encoding='ascii')
names=dict(json.loads(x) for x in (d/'tasks31.jsonl').read_text().splitlines())
report={}
for tag,mode in [('stock-idle31',5),('stock-pause31',1),('play-all31',3),('pause-light31',1),('play-light31',3)]:
    j=json.loads((d/(tag+'.json')).read_text())
    assert all(p[1]==mode for p in [j['start'],*j['phases'],j['end']])
    a,b=j['first'],j['last']
    assert len(a[2])==len(b[2])==256
    ms=(sum(b[:2])-sum(a[:2]))/2
    times={names.get(i,str(i)):sum((v-u)%2**32 for u,v in zip(x,y)) for i,(x,y) in enumerate(zip(a[2],b[2]))}
    assert len(times)==256 and all(t<2*ms for t in times.values())
    total=sum(times.values())
    ptp=sum(v for k,v in times.items() if k.startswith(('EXSUSB','PTP')))
    au=sum(v for k,v in times.items() if k.startswith(('AU','AAC','SND','BPSND')))
    row=dict(scope='selected 41' if j.get('hot') else 'all 256',mode=mode,ms=ms,scans_ms=[a[1]-a[0],b[1]-b[0]],
        task_ms=total,usb_ptp_ms=ptp,named_sound_ms=au,one_core_pct=round(100*total/ms,2),
        excluding_named_usb_one_core_pct=round(100*(total-ptp)/ms,2))
    print(tag,row)
    row['tasks_ms']={k:v for k,v in sorted(times.items(),key=lambda kv:-kv[1]) if v}
    report[tag]=row
(d/'stock-profile31.json').write_text(json.dumps(report,indent=2),encoding='ascii')
