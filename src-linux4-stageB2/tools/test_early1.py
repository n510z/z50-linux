"""Execute the actual early panel code using synthetic MMIO. No real devices."""
from early1 import *
import sys
retro = sys.argv[1:] == ["--retro"]
variant4=sys.argv[1:2]==["--early4"]
variant3=variant4 or sys.argv[1:2]==["--early3"]
variant2 = retro or variant3 or sys.argv[1:2] == ["--early2"]
if variant2:
    from early2 import build, out
    if variant3:from early3 import build,out
    if len(sys.argv)==3:
        import early1, early2
        src=early1.src=early2.src=Path(sys.argv[2]).resolve()
from unicorn import *
from unicorn.arm_const import *
from v4w_romtest import test_read
B=0x7f104000
F=0xdfc00000
R=B+0x89c
s,stub,L=build(True) if variant4 else build()
if retro:
    out=root/'runs/retro1/release'
    reference=s
    src=out
    s,stub=bytearray((out/'LNXSTG.BIN').read_bytes()),bytearray((out/'SAPP.BIN').read_bytes())
    check_stage((root/'runs/v4z/release/ZIMAGE').read_bytes(), (out/'INITRD.GZ').read_bytes(),stub,s,(out/'Z50.DTB').read_bytes())
    changed={i for i in range(len(s)) if reference[i]!=s[i]}
    allowed={i for start,end in [(0x87c,0x884),(0x890,0x898),(0x1b74,0x1b78),(0x1b88,0x1b94)] for i in range(start,end)}
    assert len(s)==len(reference) and changed and changed<=allowed
    old=bytearray((root/'runs/v4z/release/LNXSTG.BIN').read_bytes())
    for i in changed:old[i]=s[i]
assert (out/'SAPP.BIN').read_bytes()==stub and (out/'LNXSTG.BIN').read_bytes()==s
for a,reg,n in [(0xba,'r6',len(s)),(0xfa,'r5',len(s)//4)]:
 i=next(md.disasm(stub[a:],a))
 assert i.mnemonic=='movw' and i.op_str==f'{reg}, #{n:#x}'
assert sum(x for x, in struct.iter_unpack('<I',s))&0xffffffff==struct.unpack_from('<I',stub,0x180)[0]
if not retro:old=(src/'LNXSTG.BIN').read_bytes()
assert not (set(i for i in range(len(old)) if s[i]!=old[i])-set(range(0x66,0x6a))-set(range(0x9a,0x9e))-set(range(0x3c4,0x3c8)))
assert s[0x14b8:0x2070]==old[0x14b8:0x2070] and s[len(old)-72:len(old)]==old[-72:]
def load_stage(fail):
    m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    m.mem_map(B-0x4000,0x10000)
    m.mem_map(0xd000,0x1000)
    base=B-0x4000
    m.mem_write(base,bytes(stub))
    m.mem_write(B+len(s),b'GUARD')
    m.reg_write(UC_ARM_REG_SP,B-0x1000)
    m.reg_write(UC_ARM_REG_R0,3)
    pos=0
    def rom(c,a,n,u):
        nonlocal pos
        if a==0xd38e:
            dest=c.reg_read(UC_ARM_REG_R1)
            length=c.reg_read(UC_ARM_REG_R2)
            assert dest==B+pos and 0<length<=128 and pos+length<=len(s)
            b=s[pos:pos+length]
            if fail and pos==128:b[0]^=1
            c.mem_write(dest,bytes(b))
            pos+=length
            c.mem_write(c.reg_read(UC_ARM_REG_R3),struct.pack('<I',length))
        else:assert a==0xd4e0
        c.reg_write(UC_ARM_REG_R0,0)
        c.reg_write(UC_ARM_REG_PC,c.reg_read(UC_ARM_REG_LR))
    m.hook_add(UC_HOOK_CODE,rom,None,0xd000,0xdfff)
    end=base+(0x126 if fail else 0x110)
    m.emu_start(base+0xb7,end,count=120000)
    assert m.reg_read(UC_ARM_REG_PC)==end and pos==len(s)
    assert bytes(m.mem_read(B+pos,5))==b'GUARD'
    if not fail:assert bytes(m.mem_read(B,pos))==s
    print('SAPP',pos,'checksum rejection' if fail else 'read and checksum','PASS')
load_stage(False)
load_stage(True)
def test(mode):
 m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
 m.mem_map(B-0x4000,0x10000)
 m.mem_map(F,0x400000)
 m.mem_write(B,bytes(s))
 for a in (0x04280000,0x20140000,0x2c010000,0x2c0a0000,0x20060000):m.mem_map(a,65536)
 def put(a,v):m.mem_write(a,struct.pack('<I',v))
 def get(a):return struct.unpack('<I',m.mem_read(a,4))[0]
 def reg(n):return m.reg_read(UC_ARM_REG_R0+n)
 def setr(n,v):m.reg_write(UC_ARM_REG_R0+n,v)
 def hook(off,f):m.hook_add(UC_HOOK_CODE,lambda c,a,n,u:f(),None,B+off,B+off)
 def ret():m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
 def run(a,b):
    m.emu_start(B+a+1,B+b,count=5000000)
    assert m.reg_read(UC_ARM_REG_PC)==B+b,(mode,hex(m.reg_read(UC_ARM_REG_PC)),events[-5:])
 events=[];writes=[];ms=[];powers=[]
 def power():
    powers.append(len(events))
    m.mem_write(B+0x3000,b'\xaa'*0x800)
    put(R+228,0 if mode=='gate' else 11)
    ret()
 def check():
    events.append(reg(1));ret()
 def delay():
    ms.append(reg(1));ret()
 def ctl(c,t,a,size,value,u):
    writes.append((a,value))
    if a==0x2c0a0900:put(a+20,0 if mode=='spi' else 4)
    if a==0x04287010:put(a-4,0 if mode=='island' else 60)
 def read(c,t,a,size,value,u):
    if a==0x20145214:put(a,0 if mode=='frame' else 65536)
    if a in (0x20144100,0x20146100,0x20145200) and (mode=='stuck' or (mode=='force' and get(a)==2)):put(a,3)
 for a in (0x04280000,0x20140000,0x2c010000,0x2c0a0000,0x20060000):
    m.hook_add(UC_HOOK_MEM_WRITE,ctl,None,a,a+65535)
    m.hook_add(UC_HOOK_MEM_READ,read,None,a,a+65535)
 def tick(n):
    setr(n,0x12345670);setr(n+1,0)
    m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_PC)+5)
 hook(0x2560,ret);hook(0x48e,check);hook(0xf70,power);hook(L['pause'],delay)
 for a in ['start','end','poll']:
    for i in md.disasm(s[L[a]:L[a]+(L['end']-L['start'] if a=='start' else 48)],L[a]):
        if i.mnemonic=='mrrc':
            def ctick(i=i):
                if i.op_str.endswith('r4, r5, c14'):tick(4)
                elif i.op_str.endswith('r3, ip, c14'):
                    setr(3,0x22345670);m.reg_write(UC_ARM_REG_PC,B+i.address+5)
                else:tick(2)
            hook(i.address,ctick)
 m.reg_write(UC_ARM_REG_CPSR,0x153)
 sp=B-0x1000
 m.reg_write(UC_ARM_REG_SP,sp)
 setr(7,R);setr(1,0x21);put(R+12,48000000)
 put(F+691200,0x77777777);put(F+0x3fff00,0x56887665)
 if mode=='retry':put(R+392,0x3144434c)
 run(0x66,0x6a)
 assert m.reg_read(UC_ARM_REG_SP)==sp and reg(7)==R
 assert m.reg_read(UC_ARM_REG_CPSR)&0x1df==0x153,hex(m.reg_read(UC_ARM_REG_CPSR))
 if mode=='retry':
    assert not powers and not writes and get(R+396)==0x7f
 elif mode in ('spi','island','frame','gate'):
    assert get(R+396)==0x7c and get(R+392)==0x3144434c
 else:
    assert get(R+396)==0x74 and get(R+400)==0x12345670
    assert events==[0x71,0x72,0x73,0x74]
    expected=[(int(x.split()[1],0),int(x.split()[2],0)) for x in (root/'initrd-src/lcd_sequence.txt').read_text().splitlines() if x.startswith('poke ')]
    assert writes[:len(expected)]==expected and len(expected)==1082
    assert 0<sum(ms)<3*48000000
    assert get(F+0x180000)==0xffffffff and get(F+0x200000)==0x10101010 and get(F+0x280000)==0x80808080
    if variant3:
        p=L['portrait']
        for y in range(97):
            line=b"".join(s[p+4*j:p+4*j+4]*2 for v in s[p+64+46*y:p+64+46*y+46] for j in (v&15,v>>4))
            for dy in range(4):
                assert bytes(m.mem_read(F+(64+4*y+dy)*1440,736))==line
    if variant4:
        from early4 import labels
        def check_label(index):
            for column,bits in enumerate(labels()[index*66:(index+1)*66]):
                for bit in range(7):
                    color=0x7d83efef if bits>>bit&1 else 0x7c851717
                    assert get(F+1440*(221+bit*3)+780+8*column)==color
        check_label(0)
        initial=bytes(m.mem_read(F,691200))
    setr(4,B+0x860);setr(5,0xa0108000);setr(6,0x300000)
    run(0x3c4,0x3c8)
    assert reg(2)==0x2020 and reg(6)==0x300000
    assert get(F+378060+(12 if variant3 else 20)*4)==get(B+L['frame']+124)
    if variant4 and mode=="normal":
        assert get(B+0x3dfc)==26
        assert initial[300*1440:320*1440]!=bytes(m.mem_read(F+300*1440,20*1440))
        for count in (3,8,16,23,32,42,55,62,64):
            put(B+0x3dfc,count)
            m.reg_write(UC_ARM_REG_LR,B+0x3c9)
            run(L['spin'],0x3c8)
            check_label(2 if count>=62 else 1 if count>=42 else 0)
            co,si=struct.unpack_from("<bb",s,L["trig"]+2*(count%32))
            for yy in range(-35,36):
                line=bytes(m.mem_read(F+(308+4*yy)*1440,736))
                for xx in range(-35,36):
                    x,y=55+xx,61+yy
                    if xx*xx+yy*yy<=1225:
                        x=(7104+xx*co+yy*si)>>7
                        y=(7872+yy*co-xx*si)>>7
                    assert 0<=x<92 and 0<=y<97
                    pos=(64+4*y)*1440+x*8
                    assert line[(55+xx)*8:(56+xx)*8]==initial[pos:pos+8],(xx,yy,x,y,count)
        print("WHEEL-AND-LABELS-PASS")
    assert get(F+691200)==0x77777777 and get(F+0x3fff00)==0x56887665
 run(0x9a,0x52a if mode=='stuck' else 0x9e)
 if mode=='stuck':assert events[-1]==0x7d and get(R+392)!=0 and reg(0)==13
 elif mode in ('normal','force'):assert get(R+396)==0x75 and not get(R+392)
 assert len(powers)==1
 print(mode,'events',events,'writes',len(writes),'delay_ms',sum(ms)/48000,flush=True)
for mode in ('normal','retry','gate','spi','island','frame','force','stuck'):test(mode)
for case in ('','short','long','changed'):test_read(bytes(s),(src/'Z50.DTB').read_bytes(),case)
print('EARLY-4-PASS' if variant4 else 'EARLY-3-PASS' if variant3 else 'RETRO-BOOT-PASS' if retro else ('EARLY-2-PASS' if variant2 else 'EARLY-1-PASS'))
