"""v4w fast path for the measured Z50 r109 layout. No new device accesses."""
import struct,zlib
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB)
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
def asm(text,pc):
    return bytes(ks.asm(text,pc)[0])
def patch(buf,pc,old,new):
    if type(old)==str:old=bytes.fromhex(old)
    if len(new)!=len(old) or buf[pc:pc+len(old)]!=old:raise ValueError((hex(pc),buf[pc:pc+len(old)].hex(),old.hex(),new.hex()))
    buf[pc:pc+len(old)]=new
def br(pc,target,op='bl'):
    code=asm(f'{op} #{target}',pc)
    ins=next(md.disasm(code,pc))
    assert len(code)==4 and int(ins.op_str[1:],0)==target
    return code
def table():
    out=[]
    for v in range(256):
        for _ in range(8):v=(v>>1)^(0xedb88320 if v&1 else 0)
        out.append(v)
    return struct.pack('<256I',*out)

def accelerate(stage,sapp):
    initial=len(stage)
    assert initial in (9568,8328) and len(sapp)==436
    # Use the old long success pause for both parts of the success flash.
    # Keep the original 2M/16M timing for the separate fault blink codes.
    for buf,pos in [(sapp,0x18c),(stage,0x840)]:
        patch(buf,pos,'00127a00',struct.pack('<I',140000))
    patch(sapp,0x12c,'1649',bytes.fromhex('1749'))
    patch(stage,0x51c,'c749',bytes.fromhex('c849'))
    def add(src):
        start=len(stage)
        stage.extend(asm(src,start))
        stage.extend(bytes(-len(stage)%4))
        return start
    # Invalidate instruction cache after loading stage 2. Enable it for
    # ROM FAT + checksum only. No change to translation or D-cache.
    on=add("""
      mrrc p15,0,r2,r3,c14
      str r2,[r7,#368]
      str r3,[r7,#372]
      dsb sy
      movs r0,#0
      mcr p15,0,r0,c7,c5,0
      dsb sy
      isb sy
      mrc p15,0,r0,c1,c0,0
      orr r0,r0,#0x1000
      mcr p15,0,r0,c1,c0,0
      isb sy
      b.w #0x48e
    """)
    off=add("""
      ldr r0,[r7,#8]
      tst r0,#0x1000
      bne restore_done
      dsb sy
      mrc p15,0,r0,c1,c0,0
      bic r0,r0,#0x1000
      mcr p15,0,r0,c1,c0,0
      isb sy
    restore_done:
      b.w #0x20c
    """)
    # 0x90 is the last full checkpoint before ROM stops the system timer.
    stamp=add("""
      mrrc p15,0,r2,r3,c14
      str r2,[r7,#376]
      str r3,[r7,#380]
      b.w #0x48e
    """)
    post_on=add("""
      bic r0,r0,#0x2000
      orr r0,r0,#0x1000
      bx lr
    """)
    patch(stage,0x66,'00f012fa',br(0x66,on))
    patch(stage,0x88,'00f0c0f8',br(0x88,off))
    patch(stage,0xa0,'00f0f5f9',br(0xa0,stamp))
    patch(stage,0x10e,'20f40050',br(0x10e,post_on))
    # Only sub-sector calls. Keep BLX, byte count, EOF and all error handling.
    read=add("""
      mov.w r2,#256
      cmp r6,r2
      it lo
      movlo r2,r6
      bx lr
    """)
    patch(stage,0x3a0,'8022802e38bf3246',br(0x3a0,read)+asm('nop;nop',0x3a4))
    crc=add("""
      mvn r2,#0
      adr.w r12,tab
      cmp r1,#4
      blo tail
    words:
      ldr r3,[r0],#4
      eors r2,r3
    """+"""
      uxtb r3,r2
      ldr r3,[r12,r3,lsl #2]
      eor r2,r3,r2,lsr #8
    """*4+"""
      subs r1,#4
      cmp r1,#4
      bhs words
    tail:
      cbz r1,done
    last:
      ldrb r3,[r0],#1
      eors r2,r3
      uxtb r3,r2
      ldr r3,[r12,r3,lsl #2]
      eor r2,r3,r2,lsr #8
      subs r1,#1
      bne last
    done:
      mvns r0,r2
      bx lr
      .align 2
    tab:
    """)
    stage.extend(table())
    patch(stage,0x414,'00f029f8',br(0x414,crc))
    # Original POST occupied 0xbb8 of 0xc00. Use the remaining 72 bytes,
    # leaving the boot stacks, service, report trailer and MXIC code alone.
    # The kernel was staged at A0008000 and reliably reappears at C0008000.
    # Only on a whole-image CRC match enter the existing A16 test. It
    # re-verifies the source, copies to 81008000, verifies the copy, patches
    # DTB. The old full alias scan + chunk recovery is still the fallback.
    post=0x2070
    ext=asm("""
      bne legacy
      ldr.w r4,[pc,#0]
      str r4,[r7,#40]
      mov r0,r4
      mov r1,r9
      bl #0x1ac2
      str r0,[r7,#52]
      cmp r0,r10
      bne legacy
      b.w #0x19c6
    legacy:
      mov r4,r5
      movs.w r11,#4
      b.w #0x1820
    """,post)
    ext=bytearray(ext)
    # Load C0008000 literal already used at 0x18da, relative within POST.
    patch(ext,2,'dff80040',asm('ldr.w r4,[pc,#-0x218]',post+2))
    done=post+len(ext)
    ext.extend(asm("""
      mrrc p15,0,r2,r3,c14
      strd r2,r3,[r7,#384]
      b.w #0x1e6c
    """,done))
    assert len(ext)<=72 and post-0x14b8==0xbb8
    ext.extend(bytes(72-len(ext)))
    copy=add("""
      adr.w r2,extra
      addw r3,r1,#0xbb8
      movs r4,#18
    more:
      ldr r5,[r2],#4
      str r5,[r3],#4
      subs r4,#1
      bne more
      movw r2,#0x2ee
      bx lr
      .align 2
    extra:
    """)
    stage.extend(ext)
    patch(stage,0x1472,asm('movw r2,#0x2ee',0x1472),br(0x1472,copy))
    patch(stage,0x181a,'2c465ff0040b',br(0x181a,post,'b.w')+bytes.fromhex('00bf'))
    patch(stage,0x1a88,'00f0f0f9',br(0x1a88,done))
    assert len(stage)<0x8000 and len(stage)%4==0
    for pc,reg,div in [(0xba,6,1),(0xfa,5,4)]:
        mov=lambda n:asm(f'movw r{reg},#{n//div}',pc)
        patch(sapp,pc,mov(initial),mov(len(stage)))
    struct.pack_into('<I',sapp,0x180,sum(x for x, in struct.iter_unpack('<I',stage))&0xffffffff)
    return dict(on=on,off=off,crc=crc,copy=copy,post=post,done=done,read=read)
