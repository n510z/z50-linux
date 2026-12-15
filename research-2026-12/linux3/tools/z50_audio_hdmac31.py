"""Run C2.60's stream-0 resource and pair setup only on Unicorn RAM.
The simulated DMA block is ordinary memory. No USB, no physical channel access.
"""
from z50_audio_trace30 import *
from z50_audio_queue30 import cadence

def replay():
    rows=[json.loads(line) for line in (d/'ring-225524.jsonl').read_text().splitlines()]
    stream=[r for r in rows if r['mode']==3]
    assert len(stream)>0
    for row in stream:
        assert (row['kind'],row['chan'],row['target'],row['bytes'],row['slots'],row['threshold'])==(1,'0xc1805a18','0x2c080104',96096,4,24024)
    u=uc()
    for a in (0x10053000,0x100da000,0x1018b000,0x1018c000,0x101bb000,0x119ab000,0x10173000):
        u.mem_map(a,4096,UC_PROT_READ|UC_PROT_EXEC)
        u.mem_write(a,rom[a-0x10020000:a-0x10020000+4096])
    for a in (0xc1800000,0xc1901000,0x2c030000):u.mem_map(a,4096)
    def words(addr,n=1):return list(struct.unpack('<%dI'%n,u.mem_read(addr,4*n)))
    def put(addr,*vals):u.mem_write(addr,pack(vals))
    def bytes_at(addr,n):return bytes(u.mem_read(addr,n)).hex()
    lo=0xc18055cc
    off=0x11d14298-0x10020000+(lo-0xc1806c84)
    u.mem_write(lo,rom[off:off+0x500])
    for addr in range(0xc18057f0,0xc1805910,36):
        k=words(addr)[0]
        assert k==0x132+(addr-0xc18057f0)//36
        put(0xc1901a08+4*k,addr)
    # The OEM init calls the board resource getters before audio starts.
    u.reg_write(UC_ARM_REG_SP,0x2000f000)
    u.emu_start(0x1005309f,0x100530d6,count=500)
    assert words(0xc1800018)==[0x119ab792]
    call(u,0x100db2ba,0,0)
    table=0xc1d4962c
    ids=list(struct.unpack('<8H',u.mem_read(table,16)))
    assert ids[:2]==[0x132,0x133]
    rec,chan=0xc1d4954c,0xc1805a18
    assert words(chan,2)==[0x108,0]
    call(u,0x100d7ade,chan,table)
    handles=words(0xc18059dc,2)
    assert handles==[0xc18057f0,0xc1805814]
    resources=[]
    for handle in handles:
        resource,ptr,irq,handler=words(handle,4)
        registers=words(ptr,4)
        resources.append(dict(resource=hex(resource),raw_irq=irq,handler=hex(handler),reg=list(map(hex,registers))))
    base=0x30000000 # fictitious and deliberately not mapped, no sample data needed
    put(rec,base,96096,4,0,1,24024,chan,0x2c080104,1,0,0,0,0,1)
    events=[]
    def code(u,pc,size,ctx):
        if pc==0x10173018:
            a,n=u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)
            assert n==24
            u.mem_write(a,bytes(n))
            u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    def write(u,k,a,n,v,x):
        assert n==4 and 0x2c030010<=a<0x2c030030
        events.append((hex(u.reg_read(UC_ARM_REG_PC)),hex(a),hex(v)))
    u.hook_add(UC_HOOK_CODE,code)
    u.hook_add(UC_HOOK_MEM_WRITE,write,begin=0x2c030000,end=0x2c030fff)
    transfers=[]
    for i in range(10):
        reg=0x2c030010+16*(i%2)
        # Model completion of the previous descriptor before each channel reuse.
        put(reg,0,0,0,0)
        events.clear()
        assert call(u,0x100daeca,rec,i%2)==0
        a,b,source,target=words(reg,4)
        assert len(events)==6 and a>>31 and not a&(1<<29)
        assert (a>>24)&31==3+i%2 and a&65535==24024-1
        assert b&0x3000000==0x1000000 and (b>>26)&3==2
        assert target==0x2c080104 and source==base+(i%4)*96096
        transfers.append(dict(slot=i%4,channel=i%2,request=(a>>24)&31,words=(a&65535)+1,
                            ctrl_a=hex(a),ctrl_b=hex(b),target=hex(target),trace=events.copy()))
    out=dict(simulation_only=True,ids=ids,handles=list(map(hex,handles)),resources=resources,cadence=cadence(rows),transfers=transfers)
    (d/'hdmac31-model.json').write_text(json.dumps(out,indent=2))
    print(resources,transfers[0],transfers[1]['ctrl_a'],len(transfers))
if __name__=='__main__':replay()
