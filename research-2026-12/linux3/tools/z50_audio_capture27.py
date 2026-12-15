"""Z50 S70R, read-only, verified codec tables only. No bulk request or MMIO."""
import sys,struct,time,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'emulator/tools/z50_usb'))
from z50_debug import DebugClient
from z50_ptp import WpdCamera
out=root/'linux3/runs/live27'
with (root/'emulator/firmware/extracted/z50-eg-stock.bin').open('rb') as f:
    f.seek(0x10632dd0-0x10020000)
    offsets=struct.unpack('<57I',f.read(228))
print(offsets,flush=True)
if offsets[:2]!=(12,332): raise ValueError('unknown image')
with WpdCamera(require_vid='vid_04b0&pid_0444') as cam:
    c=DebugClient(cam)
    c.ram_via_words=True
    print(c.probe(),'D1A6',c.property(0xd1a6),flush=True)
    c.allow_playback_mode()
    word=lambda a:int.from_bytes(c.words(a)[:4],'little')
    a,b=word(0xc1808abc),word(0xc1808b94)
    print(hex(a),hex(b),hex(b-a),flush=True)
    if b-a!=0x5acb-0x40 or not 0xc0000000<=a<b<0xd1000000: raise ValueError('table mismatch')
    def check(x):
        for i in offsets[:7]:
            if x[i]!=0xf0: raise ValueError(hex(i))
    head=c.ram(a,32)
    print(head.hex(),flush=True)
    if head[12]!=0xf0: raise ValueError('no F0')
    for i in offsets[1:7]:
        if c.ram(a+i,5)[0]!=0xf0: raise ValueError(hex(i))
    raw=c.ram(a,b-a)
    if word(0xc1808abc)!=a or word(0xc1808b94)!=b: raise ValueError('changed during acquisition')
    check(raw)
    digest=hashlib.sha256(raw).hexdigest()
    (out/('codec-'+digest[:12]+'.bin')).write_bytes(raw)
    print('read',len(raw),digest)
