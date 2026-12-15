"""Optional Z50 early2 candidate. Keep early1 inputs, clocks and MMIO intact.
Build only in memory. A separate test decides whether to export a candidate.
"""
import struct
import early1 as prev
from early_v4w import asm, br, patch
from build_v4 import check_stage
from early1 import src, sha, root

lab=root/'runs/early2'
out=lab/'candidate'
BASE=0x7f104000
BAR_LAST=0x3dfc

def build():
    s, stub, layout = prev.build()
    if len(s)!=30992 or s[0x3e00:0x3e02]!=bytes.fromhex('f0b5'):
        raise ValueError('Expected exact early1 input')
    if layout['frame']!=0x3e00 or layout['bar']!=0x3a74:
        raise ValueError('unexpected layout')
    # Dispatch both the RLE fill (r3) and three constant planes (r1).
    # The original start and renderer both save LR. Keep r1 and r4-r9 intact.
    fill=0x3b80
    bulk=asm("""
        cmp r2,#8
        blo tail
        push.w {r1,r4-r9,lr}
        mov r1,r3
        mov r4,r3
        mov r5,r3
        mov r6,r3
        mov r7,r3
        mov r8,r3
        mov r9,r3
    group:
        stmia.w r0!,{r1,r3-r9}
        subs r2,#8
        cmp r2,#8
        bhs group
        pop.w {r1,r4-r9,lr}
        cbz r2,done
    tail:
        str r3,[r0],#4
        subs r2,#1
        bne tail
    done:
        bx lr
    """,fill)
    patch(s,fill,bytes(len(bulk)),bulk)
    layout['fill']=fill
    for a,reg in ((0x3916,1),(0x3928,1),(0x3936,1),(0x3e1c,3)):
        old=asm(f'loop: str r{reg},[r0],#4; subs r2,#1; bne loop',a)
        new=asm('mov r3,r1' if reg==1 else 'nop',a)+br(a+2,fill)+asm('nop',a+6)
        patch(s,a,old,new)
    # Progress can be called many times at the same pixel. The first frame
    # already has two pairs. State is in private SRAM padding, not in BOOTLOG.
    bar=layout['bar']
    code=asm(f"""
        ldr r0,[r7,#396]
        cmp r0,#0x74
        bne leave
        push {{r4-r6,lr}}
        ldr r0,[r4,#8]
        subs r0,r0,r6
        ldr r1,[r4,#16]
        cmp r1,#0x80
        beq fraction
        ldr r2,={(src/"ZIMAGE").stat().st_size}
        add r0,r2
    fraction:
        lsrs r0,r0,#8
        movs r1,#189
        muls r0,r1
        lsrs r0,r0,#16
        cmp r0,#145
        it hi
        movhi r0,#145
        ldr r3,={BASE+BAR_LAST}
        ldr r1,[r3]
        cmp r0,r1
        bls unchanged
        str r0,[r3]
        subs r0,r0,r1
        ldr r4,=0xdfc00000+378060
        add.w r4,r4,r1,lsl #2
        ldr r5,=0x7f107e00
        ldr r5,[r5,#124]
        movs r6,#8
    row:
        mov r1,r0
        mov r2,r4
    column:
        str r5,[r2],#4
        subs r1,#1
        bne column
        add.w r4,r4,#1440
        subs r6,#1
        bne row
        dsb sy
    unchanged:
        pop {{r4-r6,lr}}
    leave:
        movw r2,#0x2020
        bx lr
        .ltorg
    """,bar)
    if bar+len(code)>=fill or fill+len(bulk)>=BAR_LAST:
        raise ValueError('code would overlap')
    s[bar:bar+len(code)]=code
    patch(s,BAR_LAST,bytes(4),struct.pack('<I',2))
    struct.pack_into('<I',stub,0x180,sum(v for v, in struct.iter_unpack('<I',s))&0xffffffff)
    check_stage((src/'ZIMAGE').read_bytes(),(src/'INITRD.GZ').read_bytes(),stub,s,(src/'Z50.DTB').read_bytes())
    return s,stub,layout
