"""Fault inject the SRAM path without any device access."""
from test_v4z import *
from post_v4z import local_restore
from build_v4 import BOOT
def check(stage,k,case):
    start=0x04008000-0x14b8
    m=ram(stage,dict(done=0x2094),True)
    m.reg_write(UC_ARM_REG_R7,0x04008000)
    m.reg_write(UC_ARM_REG_SP,0x04008e00)
    m.reg_write(UC_ARM_REG_R8,start+0x1b30)
    m.reg_write(UC_ARM_REG_R6,1)
    dst=0x81008000
    src=0xc0008000
    size=(len(k)+4095)&~4095
    m.mem_map(dst,size)
    for addr in range(dst,src,0x200000):
        for offset in [0,65536]:
            if addr+offset>=dst+size:m.mem_map(addr+offset,4096)
            m.mem_write(addr+offset,struct.pack("<I",addr+offset+13))
    m.mem_map(src,(len(k)+4095)&~4095)
    m.mem_write(src,k)
    m.mem_map(0xa8000000,4096)
    faulted=[]
    def inject(m,a,n,u):
        if faulted:return
        x={1:dst,2:dst+65536,3:dst+128,4:src+128}[case]
        faulted.append(x)
        m.mem_write(x,bytes([m.mem_read(x,1)[0]^1]))
    if case:
        at=start+{1:0x19f6,2:0x19f6,3:0x195c,4:0x19f6}[case]
        m.hook_add(UC_HOOK_CODE,inject,None,at,at)
    m.emu_start(start+0x180b,start+0x1e6c,timeout=240000000)
    assert m.reg_read(UC_ARM_REG_PC)==start+0x1e6c,hex(m.reg_read(UC_ARM_REG_PC))
    result=m.reg_read(UC_ARM_REG_R1)
    assert bool(faulted)==bool(case)
    assert result==[0x224,0x225,0x225,0x225,0x230][case],(case,hex(result))
    if result!=0x230:
        selected=u32(bytes(m.mem_read(start+0x1b34,4)),0)
        assert selected==(dst if case==0 else src)
        assert bytes(m.mem_read(selected,len(k)))==k
    print("POST",case,"checkpoint",hex(result),"PASS",flush=True)
if __name__=="__main__":
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else BOOT
    k,r,s,l,d=[(folder/n).read_bytes() for n in ("ZIMAGE","INITRD.GZ","SAPP.BIN","LNXSTG.BIN","Z50.DTB")]
    stub=bytearray(s)
    stage=bytearray(l)
    if folder==BOOT:local_restore(stage,stub)
    check_stage(k,r,stub,stage,d)
    print(hashlib.sha256(stage).hexdigest(),hashlib.sha256(k).hexdigest(),flush=True)
    for idx in range(5):check(bytes(stage),k,idx)
    print("POST-V4Z-PASS")
