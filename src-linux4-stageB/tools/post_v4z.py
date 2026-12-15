"""Z50 v4z POST. Validate the restored A16 pair in place, keeping the source
CRC before the A16 test, the target CRC and the upper-bank fallback CRC.
No instructions or data outside the original SRAM allocation are needed.
"""
from early_v4w import asm,patch,md
import struct
def local_restore(stage,stub):
    # Only this entry comes from the v4w fast path. r4 remains C0008000.
    assert stage[-72:-46].hex()=="0bd15ff81842bc6220464946fff721fd7863504501d1fff79ebc"
    assert stage[0x19c6:0x19f6].hex()=="dff89c54"+"05f5803c"+"2868dcf800102d60ccf800c0bff34f8f2a68dcf80030ccf800102860bff34f8faa4288d1634586d1"
    # If the A16 pair no longer matches the saved values, do not copy
    # to that bank. Recheck the complete high image at 1904 as before.
    pc=0x19f6
    src="""ldr r2,[r5]
        ldr.w r3,[r12]
        cmp r2,r0
        bne #0x1904
        cmp r3,r1
        bne #0x19f4
        add.w r5,r5,#0x200000
        cmp.w r5,#0xc0000000
        blo #0x19ca
        nop"""
    code=asm(src,pc)
    assert len(code)==26
    assert [int(i.op_str[1:],0) for i in md.disasm(code,pc) if i.mnemonic in ('bne','blo')]==[0x1904,0x19f4,0x19ca]
    patch(stage,pc,"05f50015b5f1404fe4d3dff858442046494600f05bf8504504d1",code)
    struct.pack_into("<I",stub,0x180,sum(n for n, in struct.iter_unpack("<I",stage))&0xffffffff)
