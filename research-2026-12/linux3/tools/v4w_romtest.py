"""Emulate the actual v4w ARM file-read routine, with ROM functions stubbed."""
from test_v4w import *
from unicorn.arm_const import UC_ARM_REG_R0 as R0,UC_ARM_REG_R1 as R1,UC_ARM_REG_R2 as R2,UC_ARM_REG_R3 as R3
def test_read(stage,data,fault):
    m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    base=0x7f104000
    m.mem_map(base,0x10000)
    m.mem_write(base,stage)
    m.mem_map(0xa8000000,0x1000)
    m.mem_map(0xd000,0x1000)
    report=base+0x89c
    m.reg_write(UC_ARM_REG_R7,report)
    m.reg_write(UC_ARM_REG_SP,base+0xff00)
    m.reg_write(UC_ARM_REG_LR,base+0x79)
    m.reg_write(R0,base+0x874)
    step=508 if stage[0x3c0:0x3c2]==bytes.fromhex("e805") else 256
    cursor=0
    calls=[]
    def rom(m,a,n,u):
        nonlocal cursor
        if a==0xd2f4:m.reg_write(R0,3)
        elif a==0xd38e:
            addr,length,out=[m.reg_read(r) for r in (R1,R2,R3)]
            assert m.reg_read(R0)==3
            if cursor<len(data):
                assert length==min(step,len(data)-cursor)
                assert addr==0xa8000000+cursor
                chunk=data[cursor:cursor+length]
                if fault=='short':chunk=chunk[:-1]
                if fault=='changed' and cursor==0:chunk=bytes([chunk[0]^1])+chunk[1:]
                m.mem_write(addr,chunk)
                cursor+=len(chunk)
            else:
                assert length==1
                chunk=b'x' if fault=='long' else b''
                if chunk:m.mem_write(addr,chunk)
            m.mem_write(out,struct.pack('<I',len(chunk)))
            calls.append(length)
            m.reg_write(R0,0)
        else:assert a==0xd4e0;m.reg_write(R0,0)
        m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    m.hook_add(UC_HOOK_CODE,rom,None,0xd000,0xdfff)
    def tick(m,a,n,u):
        m.reg_write(R0,123456+len(calls));m.reg_write(R1,2)
        m.reg_write(UC_ARM_REG_PC,a+5)
    m.hook_add(UC_HOOK_CODE,tick,None,base+0x470,base+0x470)
    # Simulate the existing report writer without issuing a real SD transaction.
    def report_write(m,a,n,u):
        assert m.reg_read(R0)==report
        m.reg_write(R0,0)
        m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    m.hook_add(UC_HOOK_CODE,report_write,None,base+0x670,base+0x670)
    m.hook_add(UC_HOOK_MEM_INVALID,lambda em,access,a,size,v,u:print("unmapped",hex(a),"pc",hex(em.reg_read(UC_ARM_REG_PC))))
    run(m,base+0x368,base+0x78,1000000)
    result=m.reg_read(R0)
    if not fault:
        assert result==0 and bytes(m.mem_read(0xa8000000,len(data)))==data
        assert struct.unpack('<I',m.mem_read(report+4,4))[0]==0x86
        w=struct.unpack('<16I',m.mem_read(report,64));assert sum(w)&0xffffffff==0
    else:assert result>0
    print(f'{fault or "normal"} rc={result} calls={len(calls)} last={calls[-1]}')
if __name__=='__main__':
    out=ROOT/'runs/v4w/release'
    stage=(out/'LNXSTG.BIN').read_bytes()
    print(hashlib.sha256(stage).hexdigest())
    for case in ('','short','long','changed'):
        test_read(stage,(out/'Z50.DTB').read_bytes(),case)
    print('ROM-INTERFACE-PASS')
