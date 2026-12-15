"""Isolated, read-only comparison. Never accesses the camera or any USB port."""
from pathlib import Path
import hashlib,struct, re
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB
from unicorn.arm_const import *
here=Path(__file__).resolve().parent
base=here.parents[2]
def blob(n,h):
    b=(base/'emulator/firmware/extracted'/n).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h
    return b
eg=blob("z50-eg-stock.bin","57e834fac8f921c18c99abe0b1469edbaca71cb1957794bb9f138bd223d30fc1")
ex=blob("ex1630_021000.bi","f3fbb6b2c16e6c96194319114dd133b6d757426d3ee6728f30de72aa7e142973")
assert struct.unpack_from("<2I",ex,0x41194)==(6,0x8028c3d)
m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
for addr,n in [(0x10020000,0x250000),(0xc2554000,0x2000),(0x20000000,0x40000),(0x08000000,0x80000)]:
    m.mem_map(addr,n)
m.mem_write(0x10020000,eg[:0x250000])
m.mem_write(0x08000000,ex[:0x80000])
def call(pc,*args,stop=0x2003e000):
    m.reg_write(UC_ARM_REG_LR,0x2003e001)
    m.reg_write(UC_ARM_REG_SP,0x2003c000)
    for r,v in zip([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2],args):m.reg_write(r,v)
    m.emu_start(pc|1,stop,count=16000)
    assert m.reg_read(UC_ARM_REG_PC)==stop,hex(m.reg_read(UC_ARM_REG_PC))
def frame(name):
    src=(base/'linux4/initrd-src'/name).read_text()
    pat=r"(?:want\s*:=\s*\[256\]byte|body\s*:=\s*\[106\]byte)\{([^}]+)\}"
    data=bytearray(256 if 'test' in name else 106)
    for k,v in re.findall(r'(\w+):\s*(\w+)', re.search(pat,src).group(1)):
        data[int(k,0)]=int(v,0)
    return bytes(data)
q=frame('power_off_test.go')
body=frame('power_off.go')
assert sum(q)%256==255 and q[:8]==bytes([1,2,106,0,0,0,0,0]) and q[8:114]==body
arg=0x20020000
msg=arg+0x80
out=msg+0x80
for branch in (1,4):
    call(0x1023f246,branch,2,arg+4)
    masks=struct.unpack('<4I',m.mem_read(arg+4,16))
    assert masks==(0x389,0,1,0)
    m.mem_write(arg,struct.pack('<HH',0,30))
    m.mem_write(msg+4,struct.pack('<I',arg))
    call(0x10243c62,msg,out)
    addr,n,route,op=struct.unpack('<4I',m.mem_read(out,16))
    assert (n,route,op)==(106,2,6)
    assert m.mem_read(addr,n)==body
    print('EG wake branch',branch, 'body identical',n,'bytes', hex(addr))
m.mem_write(msg+4,struct.pack('<I',addr))
call(0x08028c3c,msg,stop=0x80213ae)
assert m.reg_read(UC_ARM_REG_R1)==4 and m.mem_read(0x20010fde,106)==body
call(0x08028c7c,0x20010fde,out+0x40)
print('EXMCU event 4, wake bits',m.mem_read(out+0x40,16).hex())
assert any(m.mem_read(out+0x40,16))
call(0x0802809c,stop=0x080280d0)
assert m.reg_read(UC_ARM_REG_R4)==0
assert m.mem_read(m.reg_read(UC_ARM_REG_R5)+10,2)==b'\x1e\x00'
print("EXMCU off=0 holdoff=30 checksum",hex(q[255]))
print("STOCK-26-PASS")
