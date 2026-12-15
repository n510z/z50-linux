"""Execute the compiled ARM .text of the v4z ioctl path with model user copies."""
import hashlib,re,struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0 as R0,UC_ARM_REG_SP as SP,UC_ARM_REG_LR as LR,UC_ARM_REG_PC as PC
d=Path(__file__).resolve().parent
assert hashlib.sha256((d/'driver.o').read_bytes()).hexdigest()=='d9db9b64b9dcaad9b454e80637872d1e05b795617eac6c2eea4f1b6cbc5f2a76'
calls={int(k,16):v for k,v in re.findall(r'([0-9a-f]+): R_ARM_CALL\s+(\w+)',(d/'driver-asm.txt').read_text())}
B=0x100000
F,D,U,POOL=0x140000,0x148000,0x150000,0xd0000000
END=0x1fff00
M=1024*1024
a=Uc(UC_ARCH_ARM,UC_MODE_ARM)
a.mem_map(B,M)
a.mem_write(B,(d/'driver.text').read_bytes())
def put(addr,v):a.mem_write(addr,struct.pack('<I',v))
def get(addr):return struct.unpack('<I',a.mem_read(addr,4))[0]
put(F+144,D)
put(D+0x3c,POOL)
log=[]
locks=[]
def stub(a,pc,size,unused):
    name=calls.get(pc-B)
    if name is None:return
    x,y,n=[a.reg_read(R0+i) for i in range(3)]
    if name=='mutex_lock':
        assert not locks
        locks.append(x)
    elif name=='mutex_unlock':assert locks.pop()==x
    elif name=='__put_user_4':put(x,n)
    elif name=='arm_copy_from_user':
        if y==U:
            assert n==24
            a.mem_write(x,bytes(a.mem_read(y,n)))
        else:
            assert y==0x300000 and POOL<=x<x+n<=POOL+128*M
            log.append((x-POOL,n))
    else:raise AssertionError((hex(pc),name))
    a.reg_write(R0,0)
    a.reg_write(PC,pc+4)
a.hook_add(UC_HOOK_CODE,stub)
def ioctl(cmd):
    for reg,v in [(SP,END-1024),(LR,END),(R0,F),(R0+1,cmd),(R0+2,U)]:a.reg_write(reg,v)
    a.emu_start(B+0x1fe0,END,count=1000)
    assert not locks and a.reg_read(PC)==END
    v=a.reg_read(R0)
    return v if v<2**31 else v-2**32
def feed(part,off,n=M,last=0,rc=0):
    before=len(log)
    a.mem_write(U,struct.pack('<QIIII',0x300000,part,off,n,last))
    ret=ioctl(0x40185a15)
    assert ret==rc,(part,off,n,last,ret,rc)
    assert log[before:]==([] if rc else [((part%2)*64*M+off,n)])
assert ioctl(0x80045a14)==0 and get(U)==64*M
feed(0,0,rc=-22)
a.mem_write(D+0x29,b'\x01')
put(D+0x14c,1)
feed(0,0,M+1,rc=-22)
feed(0,0,0,rc=-22)
feed(0,1,rc=-22)
feed(1,0,rc=-22)
feed(0,0,last=2,rc=-22)
size=1164658969
for part in range(18):
    if part>=2:
        feed(part,0,rc=-11)
        put(D+0x160,part-1)
    for off in range(0,min(64*M,size-part*64*M),M):
        left=size-part*64*M-off
        feed(part,off,min(M,left),int(left<=M))
assert sum(n for _,n in log)==size and get(D+0x158)==18 and get(D+0x154)==1
feed(18,0,rc=-22)
print("ARM-IOCTL-PASS caps=64MiB chunks=%d bytes=%d parts=18 waits=16 EOF=1"% (len(log),size))
