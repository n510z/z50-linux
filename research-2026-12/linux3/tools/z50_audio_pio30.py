"""Offline Z50 C2.60 IF0 TX. Trace firmware with the measured Linux reset state.
No access to USB or physical MMIO. No emulation of audio timing or pin mux.
"""
from z50_audio_trace30 import *

def trace(dma):
    u=uc()
    for a in [0x100da000,0x100dc000]:
        u.mem_map(a,4096,UC_PROT_READ|UC_PROT_EXEC)
        u.mem_write(a,rom[a-0x10020000:a-0x10020000+4096])
    base=0x2c080000
    u.mem_map(base,4096)
    def word(a):return struct.unpack('<I',u.mem_read(a,4))[0]
    def put(a,v):u.mem_write(a,pack([v]))
    regs=[0x108,0x10c,0x110,0x114,0x118,0x140,0x148]
    log=(d/'physical-if30.log').read_text().splitlines()
    initial=[int(x,16) for x in log[log.index('status=0 IF0')+2].split()]
    assert len(initial)==len(regs)
    for off,v in zip(regs,initial):put(base+off,v)
    chan=0xc1805a18
    state=0xc1d4954c
    put(chan,0x108)
    put(state+0x18,chan)
    put(state+0x14,7)
    put(0x2000f000,1)
    events=[]
    def wr(u,k,a,n,v,x):
        if base<=a<base+4096:
            events.append([hex(u.reg_read(UC_ARM_REG_PC)),hex(a),hex(v)])
    def ctrl(u,pc,n,x):
        # Assume resource acquisition succeeded. Skip transfer in initialization.
        if pc in [0x100dad56,0x100daeca]:
            u.reg_write(UC_ARM_REG_R0,0)
            u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_MEM_WRITE,wr)
    u.hook_add(UC_HOOK_CODE,ctrl)
    buf=0x20001000
    u.mem_write(buf,bytes([3,0,3]))
    call(u,0x100d7d44,chan,buf)
    call(u,0x100dafce,0,0)
    assert word(state+0x1c)==base+0x104
    if not dma:
        # Same format, select the CPU branch using the firmware's own interface.
        u.mem_write(buf,bytes(5))
        call(u,0x100d862c,chan,buf)
        assert not word(base+0x110)&0x20000000 and not word(base+0x108)&0x8000
        put(buf,0x0123fedc)
        put(buf+4,0x0001ffff)
        u.reg_write(UC_ARM_REG_R2,2)
        u.reg_write(UC_ARM_REG_R3,buf+16)
        call(u,0x100d80c4,chan,buf)
        assert word(buf+16)==2 and [x[1] for x in events[-2:]]==['0x2c080104']*2
    return dict(dma=dma,initial=list(map(hex,initial)),events=events,final={hex(k):hex(word(base+k)) for k in regs})
if __name__=='__main__':
    results=[trace(True),trace(False)]
    print(results[1])
    (d/'if0-model.json').write_text(json.dumps(results,indent=2))
