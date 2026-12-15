"""Offline C2.60 decoder IRQ -> client descriptor -> Nikon event. No live I/O."""
import struct,sys,hashlib
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_SP,UC_ARM_REG_PC,UC_ARM_REG_LR
rom=Path(sys.argv[1]).read_bytes()
print('sha256',hashlib.sha256(rom).hexdigest())
assert rom[0x102bed14-0x10020000:0x102bed18-0x10020000]==bytes.fromhex('01684548')
client=0x20001000
ctx=0x20002000
out=0xc1d770e0
stop=0x20004000
for bit,idx in [(9,0),(10,1),(4,0),(5,1)]:
    m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for addr in (0x104d5000,0x104ed000,0x102be000,0x102bf000,0x1062b000,0x10518000):
        m.mem_map(addr,4096)
        m.mem_write(addr,rom[addr-0x10020000:addr-0x10020000+4096])
    for addr,n in [(0x20000000,65536),(0xc1807000,4096),(0xc1d77000,4096),(0x24070000,4096)]:
        m.mem_map(addr,n)
    def put(a,*words):m.mem_write(a,struct.pack('<%dI'%len(words),*words))
    put(0xc1807e6c,0x102bed05,0x102bed0b)
    put(client+4,0x10518801)
    words=[1<<26,0xaea8a800,1<<26,0xb2a8a800]
    put(client+0x8c,*words)
    m.mem_write(ctx+0x18,b'\xff')
    seen=[]
    def stub(cpu,pc,size,user):
        if pc==0x102bf608:cpu.reg_write(UC_ARM_REG_R0,ctx)
        elif pc==0x10518d52:seen.append(cpu.reg_read(UC_ARM_REG_R0))
        else:return
        cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
    for pc in [0x102bf608,0x10518d52]:m.hook_add(UC_HOOK_CODE,stub,begin=pc,end=pc)
    for reg,val in [(UC_ARM_REG_LR,stop|1),(UC_ARM_REG_SP,0x2000f000),(UC_ARM_REG_R0,client),(UC_ARM_REG_R1,1<<bit)]:m.reg_write(reg,val)
    m.emu_start(0x104d5843,stop,count=5000)
    assert m.reg_read(UC_ARM_REG_PC)==stop
    got=struct.unpack('<4I',m.mem_read(out+0xf8,16))
    print('raw',hex(1<<bit),'callback',list(map(hex,seen)),'descriptors',list(map(hex,got)))
    assert seen==[1<<(20+idx)]
    assert got[idx*2:idx*2+2]==tuple(words[2*idx:2*idx+2]) and got[2-idx*2:4-idx*2]==(0,0)
    assert struct.unpack('<I',m.mem_read(0x24070c30,4))[0]==1<<bit
print('C260 BANK CALLBACK PASS')
