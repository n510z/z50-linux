"""Validate early2 stages in RAM and export only a local test pair, never SD."""
import hashlib, struct, sys, subprocess
from collections import Counter
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_SP
import early1,early2

B=early2.BASE
F=0xdfc00000
R=B+0x89c
def simulate(s):
    cpu=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    cpu.mem_map(B-0x4000,0x10000)
    cpu.mem_map(F,0x400000)
    cpu.mem_write(B,bytes(s))
    cpu.mem_write(F,b'\x5c'*0x400000)
    cpu.reg_write(UC_ARM_REG_SP,B-0x1000)
    stats=Counter()
    def instruction(u,a,n,t):stats['instructions']+=1
    def write(u,t,a,n,v,unused):stats['bytes']+=n
    def run(start,end):
        cpu.emu_start(B+start+1,B+end,count=3000000)
        assert cpu.reg_read(UC_ARM_REG_PC)==B+end
        assert cpu.reg_read(UC_ARM_REG_SP)==B-0x1000
    def setr(i,v):cpu.reg_write(UC_ARM_REG_R0+i,v)
    cpu.hook_add(UC_HOOK_CODE,instruction)
    run(0x3906,0x393e)
    first=bytes(cpu.mem_read(F,0x400000))
    print('first frame',hashlib.sha256(first[:691200]).hexdigest(),'instructions',stats['instructions'])
    initial=stats['instructions']
    stats.clear()
    cpu.hook_add(UC_HOOK_MEM_WRITE,write,None,F,F+0x3fffff)
    setr(7,R)
    frames=[]
    for state in (0x71,0x72,0x73,0x7c,0x7f,0x75):
        cpu.mem_write(R+396,struct.pack('<I',state))
        run(0x3c4,0x3c8)
    assert not stats['bytes']
    cpu.mem_write(R+396,struct.pack('<I',0x74))
    for offset in (0x860,0x874,0x888):
        dst,length=struct.unpack_from('<II',s,offset+4)
        for done in range(508,length+508,508):
            got=min(done,length)
            if (dst+got)%512:
                continue
            setr(4,B+offset);setr(5,dst+got);setr(6,length-got)
            run(0x3c4,0x3c8)
            regs=[cpu.reg_read(UC_ARM_REG_R0+j) for j in (2,4,5,6,7)]
            assert regs==[0x2020,B+offset,dst+got,length-got,R]
            frames.append(bytes(cpu.mem_read(F+378060,8*1440)))
    print('progress',len(frames),'steps',dict(stats))
    return first,frames,bytes(cpu.mem_read(F,0x400000)),initial,stats

def main():
    if not __debug__:
        raise RuntimeError('run without -O')
    lab=early2.lab
    lab.mkdir(exist_ok=True)
    baseline,oldstub,layout=early1.build()
    s,stub,new=early2.build()
    assert baseline==bytearray((early1.out/'LNXSTG.BIN').read_bytes())
    assert len(s)==len(baseline) and stub[:0x180]==oldstub[:0x180] and stub[0x184:]==oldstub[0x184:]
    assert s[layout['table']:]==baseline[layout['table']:]
    before=simulate(baseline)
    after=simulate(s)
    assert before[:3]==after[:3]
    assert after[3]<before[3] and after[4]['bytes']<before[4]['bytes']
    print('PASS first frame, every progress step and final 4 MiB equal')
    early2.out.mkdir(exist_ok=True)
    for n,b in [('SAPP.BIN',stub),('LNXSTG.BIN',s)]:
        (early2.out/n).write_bytes(b)
        print(n,len(b),early2.sha(b))
    subprocess.run([sys.executable,'-B',str(early2.root/'tools/test_early1.py'),'--early2'],check=True)
    print('EARLY-2-REGRESSION-PASS')

if __name__=='__main__':
    main()
