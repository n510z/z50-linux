"""Use only verified SRAM holes. No extra clocks, polling or LCD writes outside GR0."""
import math, struct
from early_v4w import asm,br,patch
from early2 import BASE,BAR_LAST

def labels():
    # Five columns per glyph, top bit first in the low bit.
    glyphs={
      ' ':'0000000000','A':'7e0909097e','D':'7f4141221c','E':'7f49494941',
      'I':'00417f4100','K':'7f08142241','L':'7f40404040','M':'7f020c027f',
      'N':'7f0408107f','R':'7f09192946','S':'4649494931','T':'01017f0101',
      'U':'3f4040403f','X':'6314081463','Y':'0304780403'}
    return b''.join(bytes.fromhex(glyphs[c])+bytes(1) for text in
                   ('READ KERNEL','READ SYSTEM','START LINUX') for c in text)

def animate_frame(s,layout):
    text=0x3ae4
    spin=0x3c68
    lut=0x3bb0
    strings=0x3d30
    assert len(labels())==198 and strings+198<=BAR_LAST
    def add(a,end,data):
        if a+len(data)>end:raise ValueError((hex(a),len(data),end-a))
        patch(s,a,bytes(len(data)),data)
    add(strings,BAR_LAST,labels())
    values=b''.join(struct.pack('<bb',round(127*math.cos(i*math.pi/16)),round(127*math.sin(i*math.pi/16))) for i in range(32))
    add(lut,0x3c00,values)
    # A glyph column is two pixel pairs by 7 x 3 scanlines.
    code=asm(f"""
        push {{r4-r7,lr}}
        ldr r1,={BASE+strings}
        cmp r0,#42
        blo first
        adds r1,#66
        cmp r0,#62
        blo first
        adds r1,#66
    first:
        ldr r0,={0xdfc00000+221*1440+390*2}
        ldr r2,=0x7c851717
        ldr r3,=0x7d83efef
        movs r4,#66
    column:
        ldrb r5,[r1],#1
        movs r6,#7
    bit:
        lsrs r5,#1
        ite cs
        movcs r7,r3
        movcc r7,r2
        str r7,[r0]
        str r7,[r0,#4]
        str.w r7,[r0,#1440]
        str.w r7,[r0,#1444]
        str.w r7,[r0,#2880]
        str.w r7,[r0,#2884]
        movw r7,#4320
        add r0,r7
        subs r6,#1
        bne bit
        movw r7,#30240
        subs r0,r0,r7
        adds r0,#8
        subs r4,#1
        bne column
        pop {{r4-r7,pc}}
        .ltorg
    """,text)
    add(text,0x3b80,code)
    # Inverse rotation about tile (55,61) in a radius 35 disk. Read only
    # the immutable original, never accumulate interpolation error.
    code=asm(f"""
        push.w {{r4-r11,lr}}
        ldr r0,={BASE+BAR_LAST}
        ldr r0,[r0]
        push {{r0}}
        bl #{text}
        pop {{r0}}
        and r0,r0,#31
        ldr r1,={BASE+lut}
        add.w r1,r1,r0,lsl #1
        ldrsb r8,[r1]
        ldrsb r9,[r1,#1]
        ldr r10,={BASE+layout['portrait']}
        add.w r11,r10,#64
        ldr r4,={0xdfc00000+(64+4*26)*1440+20*8}
        movs r5,#0
    rows:
        movs r6,#0
    cols:
        sub.w r0,r6,#35
        sub.w r1,r5,#35
        mul r2,r0,r0
        mla r2,r1,r1,r2
        movw r3,#1225
        cmp r2,r3
        bhi skip
        mul r2,r0,r8
        mla r2,r1,r9,r2
        mul r3,r1,r8
        mls r3,r0,r9,r3
        movw r7,#7104
        add r2,r7
        add.w r7,r7,#768
        add r3,r7
        lsrs r2,#7
        lsrs r3,#7
        movs r7,#46
        lsrs r1,r2,#1
        mla r3,r3,r7,r1
        ldrb r0,[r11,r3]
        tst r2,#1
        it ne
        lsrne r0,r0,#4
        and r0,r0,#15
        ldr.w r0,[r10,r0,lsl #2]
        mov r1,r4
        movs r2,#4
    repeat:
        str r0,[r1]
        str r0,[r1,#4]
        add.w r1,r1,#1440
        subs r2,#1
        bne repeat
    skip:
        adds r4,#8
        adds r6,#1
        cmp r6,#71
        blo cols
        add.w r4,r4,#5760
        sub.w r4,r4,#568
        adds r5,#1
        cmp r5,#71
        blo rows
        dsb sy
        pop.w {{r4-r11,pc}}
        .ltorg
    """,spin)
    add(spin,strings,code)
    patch(s,0x3ac6,asm("dsb sy",0x3ac6),br(0x3ac6,spin))
    layout.update(text=text,spin=spin,strings=strings,trig=lut)
