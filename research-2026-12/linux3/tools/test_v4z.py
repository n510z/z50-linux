"""CPU-only regression for the v4z loader. No ROM calls or hardware."""
import sys,struct,zlib,hashlib
from pathlib import Path
from unicorn import *
from unicorn.arm_const import *
from early_v4w import accelerate,md
from build_v4z import verify_z as verify,replace_kernel
from build_v4 import u32,check_stage,ROOT,demand
import test_v4_stage as old
B=old.BASE
make=old.machine
def run(m,a,e,count=0):
    m.emu_start(a+1,e,count=count,timeout=240000000)
    assert m.reg_read(UC_ARM_REG_PC)==e,hex(m.reg_read(UC_ARM_REG_PC))
def skip_ticks(m,a,n,u):
    m.reg_write(UC_ARM_REG_R2,0xabcdef20)
    m.reg_write(UC_ARM_REG_R3,2)
    m.reg_write(UC_ARM_REG_PC,a+5)
def ram(stage,layout,actual=False):
    m=make(stage)
    for reg,val in [(UC_ARM_REG_R0,B+0x14b8),(UC_ARM_REG_R1,0x04008000)]:
        m.reg_write(reg,val)
    m.mem_map(0x04008000,0x1000)
    m.mem_write(0x04008c00,b'GUARD')
    run(m,B+0x1472,B+0x1482,10000)
    assert bytes(m.mem_read(0x04008000,0xc00))==stage[0x14b8:0x2070]+stage[-72:]
    assert bytes(m.mem_read(0x04008c00,5))==b'GUARD'
    m.mem_write(B+0x2070,stage[-72:])
    where=0x04008000-0x14b8 if actual else B
    p=where+layout['done']
    m.hook_add(UC_HOOK_CODE,skip_ticks,None,p,p)
    return m
def test(pre,stage,stub,k,d):
    buf=bytearray(pre)
    ss=bytearray((V/'SAPP.BIN').read_bytes())
    # Only file CRC/lengths and corresponding DTB layout fields can vary.
    for a,n in [(0x87c,8),(0x890,8),(0x1b74,4),(0x1b88,4)]:buf[a:a+n]=stage[a:a+n]
    layout=accelerate(buf,ss)
    from build_v4x import adjust
    adjust(buf,ss,k,(out/'INITRD.GZ').read_bytes())
    block=256
    if stage[0x3c0:0x3c2]!=buf[0x3c0:0x3c2]:
        from build_v4y import sub_sector
        sub_sector(buf,ss)
        block=508
    replace_kernel(buf,ss,k)
    from post_v4z import local_restore
    local_restore(buf,ss)
    assert buf==stage and ss==stub
    for pc,reg,v in [(0xba,'r6',len(stage)),(0xfa,'r5',len(stage)//4)]:
        ins=next(md.disasm(stub[pc:],pc))
        assert ins.mnemonic=='movw' and ins.op_str==f'{reg}, #{v:#x}'
    m=ram(stage,layout)
    for n in [1,2,3,4,5,6,7,12,255,256,257,507,508,509,511,512,513,3797,65536,65539]:
        data=hashlib.shake_128(bytes([n%256])).digest(n)
        m.mem_write(B+0x5000,data)
        m.reg_write(UC_ARM_REG_R0,B+0x5000)
        m.reg_write(UC_ARM_REG_R1,n)
        run(m,B+0x414,B+0x418,5000000)
        assert m.reg_read(UC_ARM_REG_R0)==zlib.crc32(data),n
        m.reg_write(UC_ARM_REG_R6,n)
        run(m,B+0x39c,B+0x3ac,30)
        assert m.reg_read(UC_ARM_REG_R9)==min(n,block)
    print("WORD-CRC-ROM-SIZE-PASS",flush=True)
    for a,e in [(0x66,0x48e),(0x88,0x20c),(0xa0,0x48e),(0x10e,0x112)]:
        for ins in md.disasm(stage[len(pre):layout['crc']],B+len(pre)):
            if ins.mnemonic=='mrrc':m.hook_add(UC_HOOK_CODE,skip_ticks,None,ins.address,ins.address)
        run(m,B+a,B+e,100)
    # Run the three mutable snapshots. No mapping exists for the
    # immutable Image or initramfs here, so any stray load will fault.
    m=ram(stage,layout)
    for addr in [0xa0001000,0xa0002000,0xa8000000]:
        m.mem_map(addr,4096)
        m.mem_write(addr,hashlib.shake_128(str(addr).encode()).digest(4096))
    run(m,B+0x16d4,B+0x16f8,200000)
    for a in (0x1b44,0x1b58,0x1b6c):
        addr,_,n,crc,first=struct.unpack('<5I',m.mem_read(B+a,20))
        db=bytes(m.mem_read(addr,n))
        assert crc==zlib.crc32(db) and first==u32(db,0)
    assert m.reg_read(UC_ARM_REG_R8)==B+0x1b80
    print("MUTABLE-PASS")
    print("HOOK-PASS" ,flush=True)
    # Model the physical SRAM remap and the Z50's observed upper kernel.
    m=ram(stage,layout,True)
    start=0x04008000-0x14b8
    m.reg_write(UC_ARM_REG_R7,0x04008000)
    m.reg_write(UC_ARM_REG_SP,0x04008e00)
    m.reg_write(UC_ARM_REG_R8,start+0x1b30)
    m.reg_write(UC_ARM_REG_R6,1)
    size=(len(k)+4095)&~4095
    m.mem_map(0x81008000,size)
    for addr in range(0x81008000,0xc0000000,0x200000):
        for offset in (0,65536):
            if addr+offset>=0x81008000+size:m.mem_map(addr+offset,4096)
    m.mem_map(0xc0008000,(len(k)+4095)&~4095)
    m.mem_write(0xc0008000,k)
    m.mem_map(0xa8000000,4096)
    m.mem_write(0xa8000000,d)
    run(m,start+0x180a,start+0x1e6c)
    assert m.reg_read(UC_ARM_REG_R1)==0x224
    assert bytes(m.mem_read(0x81008000,len(k)))==k
    assert bytes(m.mem_read(0x04008000+384,8))==struct.pack('<II',0xabcdef20,2)
    print('SHIFTED-COPY-PASS',flush=True)
    # Preserve existing direct, split, missing chunk and DTB checks.
    orig=old.machine
    original_run=old.run
    def run_recovery(m,entry):
        run(m,B+entry,B+0x1e6c)
        return m.reg_read(UC_ARM_REG_R1)
    old.run=run_recovery
    old.machine=lambda s:ram(s,layout)
    try:
        for split in (False,True):assert old.relocate(stage,k,split)[0]==0x224
        broken=bytearray(k);broken[0x50001]^=1
        assert old.relocate(stage,bytes(broken),False)[0]==0x231
        for addr in (0x80000000,0x81000000,0xc0000000):old.dt_test(stage,d,addr)
    finally:old.machine,old.run=orig,original_run
    print("FALLBACK-PASS",flush=True)
V=ROOT/'runs/v4w/before'
if __name__=='__main__':
    out=Path(sys.argv[1])
    print(verify(out))
    test((V/'LNXSTG.BIN').read_bytes(),*( (out/f).read_bytes() for f in ('LNXSTG.BIN','SAPP.BIN','ZIMAGE','Z50.DTB')))
    from v4w_romtest import test_read
    for case in ('','short','long','changed'):
        test_read((out/'LNXSTG.BIN').read_bytes(),(out/'Z50.DTB').read_bytes(),case)
    from test_post_v4z import check
    for case in (1,2,3,4):check((out/"LNXSTG.BIN").read_bytes(),(out/"ZIMAGE").read_bytes(),case)
    print("BOOT-Z-PASS")
