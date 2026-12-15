"""Standalone SAPP LCD trial on the validated Linux3 v4z card only."""
from pathlib import Path
from early_v4w import asm,md,patch,br
import struct,hashlib,json
from build_v4 import check_stage,NAMES
root=Path(__file__).resolve().parents[1]
lab=root/'runs/early1'
src=root/'runs/v4z/release'
out=lab/'release'
sha=lambda b:hashlib.sha256(b).hexdigest()
def checked(p,h):
    b=p.read_bytes()
    if sha(b)!=h:raise ValueError(str(p))
    return b
def build():
    # v4z may have a newly compiled kernel and initrd. Verify the new
    # descriptors and require identical code outside CRC/size fields.
    from build_v4z import verify_z
    from build_v4 import CHUNKS,FULL
    verify_z(src)
    ref=checked(root/'kit/retro/v4z-stage.bin','d4924a8e52da4b7d3c95031fe052847292ca582538ac4b4ace9e62721e7b81f0')
    s=bytearray((src/'LNXSTG.BIN').read_bytes())
    stub=bytearray((src/'SAPP.BIN').read_bytes())
    spans=[(0x868,8),(0x87c,8),(0x890,8),(0x1b38,12),(0x1b74,4),(0x1b88,12),(CHUNKS,516),(FULL,4)]
    normalized=s.copy()
    for pos,size in spans:normalized[pos:pos+size]=ref[pos:pos+size]
    if normalized!=ref:raise ValueError('Unexpected v4z stage layout')
    frame=checked(root/'runs/v4y/early-frame.thumb','504dc943f5ad0c7727b151076b48e1d71b4db309953f119568fe65183f11e91b')
    seq=checked(root/'initrd-src/lcd_sequence.txt','7cd76a665a412a908d0b89b13295f9e2e88a099b7f4fbd6cf0de512514fc1aa1')
    before=len(s)
    # The existing MXIC hook snapshots 512 words at 7f107000..77ff.
    # Never place code, table or pixel runs there.
    assert before<0x3000
    s.extend(bytes(0x3800-before))
    layout={}
    def emit(name,body):
        a=len(s);layout[name]=a
        code=asm(body,a) if isinstance(body,str) else body
        s.extend(code);s.extend(bytes(-len(s)%4))
        return a
    # Store literal pairs. addr 0 encodes an explicit pause, 1 terminates.
    records=[]
    for line in seq.decode().splitlines():
        fields=line.split()
        if not fields or line.startswith('#'):continue
        if fields[0]=='delay':
            records.append((0,int(fields[1])*48000));continue
        assert fields[0]=='poke'
        addr,val=map(lambda x:int(x,0),fields[1:])
        assert addr%4==0 and addr>>16 in (0x428,0x2014,0x2006,0x2c01,0x2c0a)
        assert addr not in (0x0428113c,0x0428103c,0x0428100c,0x04282020)
        records.append((addr,val))
    assert len(records)==1089
    # Keep data within ADR reach by emitting Thumb code first.
    pause=emit('pause',"""
        mrrc p15,0,r2,r3,c14
    again:
        mrrc p15,0,r0,r3,c14
        subs r0,r0,r2
        cmp r0,r1
        blo again
        bx lr
    """)
    # r0 addr, r1 mask, r2 expected. Deadline 120 ms, plus an iteration bound.
    poll=emit('poll',"""
        push {r4-r6,lr}
        mrrc p15,0,r4,r5,c14
        ldr r6,=5760000
        movw r5,#0xffff
    read:
        ldr r3,[r0]
        ands r3,r1
        cmp r3,r2
        beq ready
        mrrc p15,0,r3,r12,c14
        subs r3,r3,r4
        cmp r3,r6
        bhs timedout
        subs r5,#1
        bne read
    timedout:
        movs r0,#1
        pop {r4-r6,pc}
    ready:
        movs r0,#0
        pop {r4-r6,pc}
        .ltorg
    """)
    stop=emit('stop',f"""
        push {{r4-r6,lr}}
        ldr r4,=0x20145200
        movs r0,#0
        str r0,[r4,#16]
        movs r6,#2
    attempt:
        ldr r5,=0x20144100
        str r6,[r5]
        add.w r5,r5,#0x2000
        str r6,[r5]
        dsb sy
        mov r0,r5
        movs r1,#1
        movs r2,#0
        bl #{poll}
        cbnz r0,failed
        sub.w r0,r5,#0x2000
        movs r1,#1
        movs r2,#0
        bl #{poll}
        cbnz r0,failed
        str r6,[r4]
        dsb sy
        mov r0,r4
        movs r1,#1
        movs r2,#0
        bl #{poll}
        cbz r0,quiet
    failed:
        cbz r6,unsafe
        movs r6,#0
        b attempt
    unsafe:
        movs r1,#0x7d
        bl #0x48e
        movs r0,#13
        b.w #0x52a
    quiet:
        dsb sy
        movw r1,#48000
        bl #{pause}
        pop {{r4-r6,pc}}
        .ltorg
    """)
    # 392 nonzero marker survives an interrupted attempt. Next power cycle
    # bypasses all early MMIO and uses the unchanged v4z power sequence.
    start=emit('start',f"""
        push {{r4-r6,lr}}
        bl #0x2560
        ldr r4,=0x3144434c
        ldr r0,[r7,#392]
        cmp r0,r4
        bne begin
        movs r0,#0x7f
        str r0,[r7,#396]
        pop {{r4-r6,pc}}
    begin:
        str r4,[r7,#392]
        movs r0,#0
        str r0,[r7,#400]
        str r0,[r7,#404]
        str r0,[r7,#408]
        str r0,[r7,#412]
        movs r1,#0x71
        str r1,[r7,#396]
        bl #0x48e
        bl #0xf70
        ldr r0,[r7,#12]
        ldr r1,=48000000
        cmp r0,r1
        bne.w nogate
        ldr r0,[r7,#228]
        cmp r0,#11
        bne.w nogate
        movs r1,#0x72
        str r1,[r7,#396]
        bl #0x48e
        ldr r0,=0xdfc00000
        movs r1,#2
        bl #0x3e00
        ldr r0,=0xdfd80000
        mov.w r1,#0xffffffff
        ldr r2,=86400
    alpha:
        str r1,[r0],#4
        subs r2,#1
        bne alpha
        ldr r0,=0xdfe00000
        mov.w r1,#0x10101010
        mov.w r2,#0x20000
    black:
        str r1,[r0],#4
        subs r2,#1
        bne black
        mov.w r1,#0x80808080
        ldr r2,=86400
    neutral:
        str r1,[r0],#4
        subs r2,#1
        bne neutral
        dsb sy
        movs r1,#0x73
        str r1,[r7,#396]
        bl #0x48e
        ldr r4,=0x7f109700
        mrs r6,cpsr
        cpsid i
    next:
        ldmia r4!,{{r0,r1}}
        cmp r0,#1
        beq finish
        blo wait
        mov r5,r0
        str r1,[r0]
        dsb sy
        lsrs r2,r0,#12
        ldr r3,=0x20144
        subs r2,r2,r3
        ldr r1,=96000
        cmp r2,#3
        it lo
        movwlo r1,#24000
    wait:
        bl #{pause}
        ldr r0,=0x2c0a0900
        cmp r5,r0
        bne notspi
        adds r0,#20
        movs r1,#5
        movs r2,#4
        bl #{poll}
        cmp r0,#0
        beq next
        movs r0,#0
        str r0,[r5,#60]
        ldr r1,=0x04282010
        ldr r2,=0x01000100
        str r2,[r1]
        b fault
    notspi:
        ldr r0,=0x04287010
        cmp r5,r0
        bne next
        subs r0,#4
        movs r1,#60
        movs r2,#60
        bl #{poll}
        cmp r0,#0
        beq next
        b fault
    finish:
        ldr r5,=0x20145214
        movs r4,#2
    refresh:
        mov.w r1,#0x110000
        str r1,[r5]
        dsb sy
        mov r0,r5
        mov.w r1,#0x10000
        mov r2,r1
        bl #{poll}
        cbnz r0,fault
        subs r4,#1
        bne refresh
        movs r0,#0
        str r0,[r5,#-4]
        dsb sy
        msr cpsr_c,r6
        mrrc p15,0,r2,r3,c14
        strd r2,r3,[r7,#400]
        movs r1,#0x74
        str r1,[r7,#396]
        bl #0x48e
        pop {{r4-r6,pc}}
    fault:
        str r5,[r7,#412]
        bl #{stop}
        msr cpsr_c,r6
    nogate:
        movs r1,#0x7c
        str r1,[r7,#396]
        bl #0x48e
        pop {{r4-r6,pc}}
        .ltorg
    """)
    end=emit('end',f"""
        ldr r0,[r7,#396]
        cmp r0,#0x7f
        bne check
        b.w #0xf70
    check:
        cmp r0,#0x74
        bne bypass
        push {{r4,lr}}
        bl #{stop}
        mrrc p15,0,r2,r3,c14
        str r2,[r7,#408]
        movs r0,#0
        str r0,[r7,#392]
        movs r0,#0x75
        str r0,[r7,#396]
        pop {{r4,pc}}
    bypass:
        bx lr
    """)
    bar=emit('bar',"""
        ldr r0,[r7,#396]
        cmp r0,#0x74
        bne leave
        push {r4-r6,lr}
        ldr r0,[r4,#8]
        subs r0,r0,r6
        ldr r1,[r4,#16]
        cmp r1,#0x80
        beq fraction
        ldr r2,=8421860
        add r0,r2
    fraction:
        lsrs r0,r0,#8
        movs r1,#189
        muls r0,r1
        lsrs r0,r0,#16
        cmp r0,#145
        it hi
        movhi r0,#145
        ldr r4,=0xdfc00000+378060
        ldr r5,=0x7f107e00
        ldr r5,[r5,#124]
        movs r6,#8
        cbz r0,barend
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
    barend:
        pop {r4-r6,lr}
    leave:
        movw r2,#0x2020
        bx lr
        .ltorg
    """)
    assert len(s)<=0x3e00
    s.extend(bytes(0x3e00-len(s)))
    emit('frame',frame)
    assert len(s)<=0x5700
    s.extend(bytes(0x5700-len(s)))
    emit('table',b''.join(struct.pack('<II',a,v) for a,v in records+[(1,0)]))
    for at,old,target in [(0x66,0x2560,start),(0x9a,0xf70,end)]:
        patch(s,at,br(at,old),br(at,target))
    patch(s,0x3c4,asm('movw r2,#0x2020',0x3c4),br(0x3c4,bar))
    assert len(s)<0x8000 and len(s)%4==0
    for pc,reg,div in [(0xba,6,1),(0xfa,5,4)]:
        mov=lambda n:asm(f'movw r{reg},#{n//div}',pc)
        patch(stub,pc,mov(before),mov(len(s)))
    struct.pack_into('<I',stub,0x180,sum(v for v, in struct.iter_unpack('<I',s))&0xffffffff)
    check_stage((src/'ZIMAGE').read_bytes(),(src/'INITRD.GZ').read_bytes(),stub,s,(src/'Z50.DTB').read_bytes())
    return s,stub,layout
if __name__=='__main__':
    s,stub,layout=build()
    out.mkdir(exist_ok=True)
    for n,b in [('LNXSTG.BIN',s),('SAPP.BIN',stub)]:
        (out/n).write_bytes(b)
        print(n,len(b),sha(b))
    print(layout)
    (lab/'layout.json').write_text(json.dumps(layout,indent=2))
