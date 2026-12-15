"""Retro 24. Reuse the validated early2 stage, MMIO sequence and frame extent."""
import early2, struct, itertools, hashlib
from pathlib import Path
from early_v4w import asm,br,patch
from build_v4 import check_stage
out=early2.root/'runs/early3/candidate'
def apply(s, animate=False):
    # Preserve the 84-byte RLE renderer, LUT and all memory above the image.
    start=0x3e00+148
    end=0x5700
    pairs=[]
    for (w,) in struct.iter_unpack('<H',s[start:end]):
        if not w:break
        pairs.extend([w>>12]*(w&4095))
    assert len(pairs)==360*480
    for y in range(480):
        n=360 if 212<=y<256 else 190
        pairs[y*360:y*360+n]=[0]*n
    runs=bytearray()
    for idx,g in itertools.groupby(pairs):
        n=sum(1 for v in g)
        while n:
            run=min(n,4095)
            runs.extend(struct.pack('<H',(idx<<12)|run))
            n-=run
    runs+=b'\0\0'
    runs.extend(bytes(-len(runs)%4))
    tile=Path(__file__).with_name("early_art.bin").read_bytes()
    if len(tile)!=4526 or hashlib.sha256(tile).hexdigest()!="b0ef31c5aafc429d779889f1d5688010b1a33e813a27465aad52cabff2a811e6":
        raise ValueError("bad screen LUT")
    palette=start+len(runs)
    if palette+len(tile)>end:raise ValueError(('frame overflow',len(runs)))
    s[start:end]=(runs+tile).ljust(end-start,b'\0')
    a=0x3c00
    code=asm(f"""
        push {{r3-r7,lr}}
        mov r6,r0
        bl #0x3e00
        movw r0,#0x6800
        movt r0,#1
        add r0,r6
        ldr r4,={early2.BASE+palette}
        add.w r5,r4,#64
        movs r6,#97
    row:
        movs r1,#46
    pair:
        ldrb r2,[r5],#1
        and r3,r2,#15
        ldr.w r3,[r4,r3,lsl #2]
        lsrs r2,r2,#4
        ldr.w r2,[r4,r2,lsl #2]
        movs r7,#4
    line:
        str r3,[r0]
        str r3,[r0,#4]
        str r2,[r0,#8]
        str r2,[r0,#12]
        add.w r0,r0,#1440
        subs r7,#1
        bne line
        sub.w r0,r0,#5760
        adds r0,#16
        subs r1,#1
        bne pair
        add.w r0,r0,#5760
        sub.w r0,r0,#736
        subs r6,#1
        bne row
        {"movs r0,#0; bl #0x3ae4" if animate else ""}
        pop {{r3-r7,pc}}
        .ltorg
    """,a)
    if a+len(code)>=early2.BAR_LAST:raise ValueError('overlap')
    patch(s,a,bytes(len(code)),code)
    patch(s,0x390a,br(0x390a,0x3e00),br(0x390a,a))
    # Reserve the rest of the progress bar for Linux startup.
    patch(s,0x3a8e,asm("movs r1,#189",0x3a8e),asm("movs r1,#84",0x3a8e))
    patch(s,0x3a94,asm("cmp r0,#145",0x3a94),asm("cmp r0,#64",0x3a94))
    patch(s,0x3a98,asm("movs r0,#145",0x3a98),asm("movs r0,#64",0x3a98))
    return palette

def build(animate=False):
    s,stub,layout=early2.build()
    before=bytes(s)
    layout['portrait']=apply(s,animate)
    if animate:
        from early4 import animate_frame
        animate_frame(s,layout)
    assert len(s)==30992 and s[:0x390a]==before[:0x390a] and s[0x5700:]==before[0x5700:]
    struct.pack_into('<I',stub,0x180,sum(v for v, in struct.iter_unpack('<I',s))&0xffffffff)
    src=early2.src
    check_stage((src/'ZIMAGE').read_bytes(),(src/'INITRD.GZ').read_bytes(),stub,s,(src/'Z50.DTB').read_bytes())
    return s,stub,layout
