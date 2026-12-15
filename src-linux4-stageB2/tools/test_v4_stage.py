"""Exercise the actual Thumb relocation logic from the pinned Z50 v4 stage.
Only the SRAM code, synthetic RAM banks and report are modeled. No device IO.
"""
import struct, sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (UC_ARM_REG_R1,UC_ARM_REG_R6,UC_ARM_REG_R7,
                              UC_ARM_REG_R8,UC_ARM_REG_PC,UC_ARM_REG_SP)
from build_v4 import verify,check_kernel,check_layout,ROOT,OLD,OUT,demand,u32,FULL,CHUNKS
from v4_sdr50 import parse
BASE=0x100000
REPORT=0x110000
LOW=0x80008000
def machine(stage):
    m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    m.mem_map(BASE,0x20000)
    m.mem_write(BASE,stage)
    m.reg_write(UC_ARM_REG_R7,REPORT)
    m.reg_write(UC_ARM_REG_SP,BASE+0x1f000)
    return m
def run(m,entry):
    # Stop before checkpoint_soft performs PIO. Check the code it would log.
    m.emu_start(BASE+entry+1,BASE+0x1e6c,timeout=30000000)
    demand(m.reg_read(UC_ARM_REG_PC)==BASE+0x1e6c,'checkpoint timeout')
    return m.reg_read(UC_ARM_REG_R1)
def relocate(stage,k,split):
    m=machine(stage)
    for i in range(4):
        m.mem_map(LOW+i*0x20000000,(len(k)+4095)&~4095)
    m.mem_write(LOW,k)
    if split:
        # No whole copy available. Recover the block modified by v4 from bank 1.
        at=94*65536
        m.mem_write(LOW+at,b'\xff'*65536)
        m.mem_write(LOW+0x20000000+at,k[at:at+65536])
    m.reg_write(UC_ARM_REG_R8,BASE+0x1b30)
    m.reg_write(UC_ARM_REG_R6,1) # kernel region only
    code=run(m,0x180a)
    report=bytes(m.mem_read(REPORT,512))
    print('split' if split else 'direct',hex(code),*[hex(u32(report,i)) for i in [40,44,48,52]],flush=True)
    if code==0x224:
        demand(bytes(m.mem_read(LOW,len(k)))==k,'kernel copy')
    return code,report
def dt_test(stage,d,addr):
    m=machine(stage)
    m.mem_map(0xa8000000,4096)
    m.mem_write(0xa8000000,d)
    m.mem_write(BASE+0x1b34,struct.pack('<I',addr+0x8000))
    demand(run(m,0x1a2c)==0x224,'DTB path')
    after=parse(bytes(m.mem_read(0xa8000000,len(d))))
    expected=parse(d)
    for key in list(expected):
        if key.startswith('/memory@80000000/'):
            val=expected.pop(key)
            if key.endswith('/reg'): val=struct.pack('>II',addr,2**32-addr)
            expected[key.replace('80000000',f'{addr:08x}')]=val
    if addr==0xc0000000:
        for tail in ['start','end']:
            key='/chosen/linux,initrd-'+tail
            expected[key]=struct.pack('>I',int.from_bytes(expected[key],'big')+0x20000000)
    demand(after==expected,'DTB mismatch '+hex(addr))
def negative(fn,*args):
    try:fn(*args)
    except ValueError as e: print('correctly rejected',e)
    else:raise ValueError('accepted stale metadata')
def main():
    failed=ROOT/'runs/v4r/failed'
    if failed.exists():
        bad=(failed/'LNXSTG.BIN').read_bytes()
        k=(failed/'ZIMAGE').read_bytes()
        log=(failed/'BOOTLOG.BIN').read_bytes()
        negative(verify,failed)
        code,rep=relocate(bad,k,False)
        demand(code==u32(log,4)==0x231 and rep[40:52]==log[40:52] and u32(rep,52)!=u32(log,44),'BOOTLOG reproduction')
        print('matched BOOTLOG.BIN code, alias, expected CRC and target. Last alias contains synthetic zeros.')
        negative(check_layout,bad,(failed/'Z50.DTB').read_bytes())
    for p in ([Path(x) for x in sys.argv[1:]] or [OUT]):
        print(p,verify(p),flush=True)
        d=(p/'Z50.DTB').read_bytes()
        if p.resolve()==OUT.resolve():
            props=parse(d)
            sd='/z50-sd/mmc@2a100000/'
            demand(sd+'no-1-8-v' in props and sd+'cap-sd-highspeed' in props
                   and props[sd+'max-frequency']==struct.pack('>I',50000000)
                   and b'z50.uhstest' not in props['/chosen/bootargs'],'normal release must use HS')
            print('HS-PASS')
        k=(p/'ZIMAGE').read_bytes()
        for suffix in ['', '_BASE']:
            path=p/('LNXSTG'+suffix+'.BIN')
            if not path.exists():continue
            stage=path.read_bytes()
            if p.resolve()==OUT.resolve():
                from early_v4u import exercise
                exercise(stage)
            for off in [0x86c,FULL,CHUNKS+94*4,CHUNKS+128*4]:
                bad=bytearray(stage)
                bad[off]^=1
                negative(check_kernel,bad,k)
            for addr in (0x80000000,0x81000000,0xc0000000):dt_test(stage,d,addr)
            print('DTB OK',path.name)
            if not suffix:
                for split in [False,True]:
                    demand(relocate(stage,k,split)[0]==0x224,'kernel failed')
    print('STAGE-PASS')
if __name__=='__main__':main()
