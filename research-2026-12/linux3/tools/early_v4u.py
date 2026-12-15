"""Z50 r109, two Thumb changes within the existing load_file/CRC span.
No allocation, no new device accesses or changes to the ROM FAT transfer."""
import struct,zlib,hashlib
OLDCRC=bytes.fromhex('70b502464ff0ff30ef4e12f8013b58400824400828bf7040013cfad10139f4d1c04370bd10b5796051ec0e0fb863')
# 46a b.w 1ac2: existing relocator nibble-wise CRC32 (r0,r1)->r0, clobbers
# r2,r3,ip,flags only. Pure PC-relative code in the same loaded stage.
# 492 b.w 46e. Preserve checkpoint r7,lr,sp and old report[56].
# mov r2,r1; mrrc p15,0,r0,r1,c14; str r0,[r7,#56]; subs r2,#128
# cmp r2,#10; bhi done; sub.w r2,r2,r2,lsr #2; addw r3,r7,#440
# str.w r0,[r3,r2,lsl #2]; done: b 498
# Successful file checkpoints 80/81/82,84/85/86,88/89/8a -> +440..472.
# +416..436 reserved for DIF1; +480..511 is the log trailer.
PATCH=bytes.fromhex('01f02abb0a4651ec0e0fb863803a0a2a05d8a2eb920207f2b81343f8220006e000bf00bf10b57960fff7ecbf00bf')
TARGET=bytes.fromhex('6ff000020ff2280c10f8013b5a4002f00f035cf8233083ea121202f00f035cf8233083ea12120139eed1d0437047000000006410b71dc8206e3bac30d9269041dc76f4516b6b5861b24d3c7105502083b8ed44930ff0e8a3d6d68cb361cbb0c2649bd4d2d38678e20aa01cf2bdbd')
def fast_boot(stage):
    if (len(PATCH)!=len(OLDCRC) or stage[0x46a:0x498]!=OLDCRC or stage[0x1ac2:0x1b30]!=TARGET or
        stage[0x89c:0x8a0]!=b'SLG1' or any(stage[0x89c+440:0x89c+476])):
        raise ValueError('r109 layout')
    stage[0x46a:0x498]=PATCH
def exercise(stage):
    from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0 as A,UC_ARM_REG_R1 as B,UC_ARM_REG_R7 as R,UC_ARM_REG_LR as L,UC_ARM_REG_SP as SP,UC_ARM_REG_PC as PC
    if stage[0x46a:0x498]!=PATCH or stage[0x1ac2:0x1b30]!=TARGET:raise ValueError("unexpected stage")
    base=0x7f104000
    m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    m.mem_map(base,0x30000);m.mem_write(base,stage)
    m.reg_write(R,base+0x89c)
    m.reg_write(SP,base+0x10000)
    for n in (1,2,7,128,3797,65536,65537):
        buf=hashlib.shake_128(str(n).encode()).digest(n)
        m.mem_write(base+0x11000,buf)
        m.reg_write(A,base+0x11000);m.reg_write(B,n);m.reg_write(L,base+0x419)
        m.emu_start(base+0x46b,base+0x418,count=2000000)
        assert m.reg_read(PC)==base+0x418 and m.reg_read(A)==zlib.crc32(buf)
    def counter(m,pc,size,data):
        m.reg_write(A,0xdcba0000|tag);m.reg_write(B,111);m.reg_write(PC,pc+5)
    m.hook_add(UC_HOOK_CODE,counter,None,base+0x470,base+0x470)
    addr=base+0x89c
    for tag in (0x20,0x21,0x80,0x81,0x82,0x84,0x85,0x86,0x88,0x89,0x8a,0x8c,0x90,0xdb,0xdc,0xee):
        old=bytearray(m.mem_read(addr,512))
        m.reg_write(B,tag);m.reg_write(SP,base+0x10000)
        m.emu_start(base+0x48f,base+0x4ae,count=256)
        assert m.reg_read(PC)==base+0x4ae and m.reg_read(R)==addr
        now=0xdcba0000|tag
        if 128<=tag<=138:
            i=tag-128
            struct.pack_into('<I',old,440+4*(i-i//4),now)
        struct.pack_into('<I',old,4,tag);struct.pack_into('<I',old,56,now)
        struct.pack_into('<I',old,60,(-sum(struct.unpack_from('<15I',old)))&0xffffffff)
        assert bytes(m.mem_read(addr,512))==old,tag
    print("PREKERNEL-CRC-LOG-PASS")
