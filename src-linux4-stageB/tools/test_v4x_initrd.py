"""Exercise the initial RAM disk descriptor independently of the Image."""
from test_v4x import *
from build_v4x import DEST
if len(sys.argv)==2:DEST=Path(sys.argv[1])
import early_v4w
s=(DEST/'LNXSTG.BIN').read_bytes()
r=(DEST/'INITRD.GZ').read_bytes()
assert len(r)%4!=0 or len(r)>4096
print(hashlib.sha256(s).hexdigest(),hashlib.sha256(r).hexdigest(),flush=True)
for which in ('same','shift','bad'):
 m=ram(s,{'done':0x2094},True)
 start=0x04008000-0x14b8
 m.reg_write(UC_ARM_REG_R7,0x04008000)
 m.reg_write(UC_ARM_REG_SP,0x04008e00)
 m.reg_write(UC_ARM_REG_R8,start+0x1b80)
 m.reg_write(UC_ARM_REG_R6,1)
 a=0xa8100000
 for addr in range(0x88100000,0x100000000,0x20000000):
    m.mem_map(addr,(len(r)+4095)&~4095)
 m.mem_write(a if which=='same' else a+0x20000000,r if which!='bad' else r[:-1]+bytes([r[-1]^1]))
 m.emu_start(start+0x180b,start+0x1e6c,count=185000000)
 assert m.reg_read(UC_ARM_REG_PC)==start+0x1e6c
 code=m.reg_read(UC_ARM_REG_R1)
 assert code==(0x22f if which=='bad' else 0x224),hex(code)
 if which!='bad':assert bytes(m.mem_read(a,len(r)))==r
 print(which,hex(code),flush=True)
print('INITRD-X-PASS')
