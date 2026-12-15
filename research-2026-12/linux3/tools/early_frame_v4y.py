"""First-frame Thumb renderer. Standalone, no LCD/clock/GPIO or SD writes.
r0 = already mapped GR0 destination, r1 = number of filled pairs (0..145).
Constrain output to 720 * 480 * 2. Validate on an emulated CPU only.
"""
from pathlib import Path
import numpy as np,struct,itertools
from early_v4w import asm
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_LR,UC_ARM_REG_PC
root=Path(__file__).resolve().parents[1]
p=root/'runs/v4y'
font=(root/'initrd-src/font.bin').read_bytes()
im=np.zeros((480,720),dtype=np.uint8)
def text(x,y,s,title=False):
    w,h,o=(26,54,95*512) if title else (16,32,0)
    for c in s:
        glyph=np.frombuffer(font,'u1',w*h,o+(ord(c)-32)*w*h).reshape(h,w)
        im[y:y+h,x:x+w][glyph>=112]=1
        x+=w
im[124:129,390:442]=2
text(388,144,'Z50 Linux',True)
text(390,215,'Reading SD card')
im[262:270,390:680]=3
y,x=np.ogrid[:480,:720]
d=(x-207)**2+(y-219)**2
im[(d<=100**2)&(d>=94**2)]=3
im[(d<=100**2)&(d>=94**2)&(x>207)&(y<219)]=2
text(168,192,'Z50',True)
def yuv(r,g,b):
    return (19595*r+38470*g+7471*b+32768)>>16,(-11056*r-21712*g+32768*b+(257<<15))>>16,(32768*r-27440*g-5328*b+(257<<15))>>16
colors=[yuv(*rgb) for rgb in [(18,24,32),(235,240,245),(105,218,178),(36,47,60)]]
lut=b''.join(bytes([a,b,(u+s+1)//2,(v+t+1)//2]) for a,u,v in colors for b,s,t in colors)
pairs=(im[:,::2]*4+im[:,1::2]).flatten()
runs=bytearray()
for index,g in itertools.groupby(pairs.tolist()):
    n=sum(1 for _ in g)
    while n:
        length=min(n,4095)
        runs+=struct.pack('<H',index<<12|length)
        n-=length
runs+=b'\0\0'
# No stack or external literal pool. Pixels are paired YYUV words.
code=asm("""
    push {r4-r7,lr}
    mov r7,r0
    adr.w r4,table
    add.w r5,r4,#64
run:
    ldrh r2,[r5],#2
    cbz r2,bar
    lsrs r3,r2,#12
    ldr.w r3,[r4,r3,lsl #2]
    ubfx r2,r2,#0,#12
put:
    str r3,[r0],#4
    subs r2,#1
    bne put
    b run
bar:
    cmp r1,#145
    bls valid
    movs r1,#145
valid:
    cbz r1,done
    movw r2,#0xc4cc
    movt r2,#5
    add r7,r2
    ldr r3,[r4,#40]
    movs r6,#8
row:
    mov r0,r7
    mov r2,r1
fill:
    str r3,[r0],#4
    subs r2,#1
    bne fill
    add.w r7,r7,#1440
    subs r6,#1
    bne row
done:
    pop {r4-r7,pc}
    .align 2
table:
""".replace('0xc4cc',hex((262*1440+390*2)&65535)),0)
blob=code+lut+runs
assert len(blob)+len((p/'release/LNXSTG.BIN').read_bytes())+72<0x8000
for value in (0,1,50,145,255):
    cpu=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    base,fb=0x7f108000,0xdfc00000
    cpu.mem_map(base,0x10000);cpu.mem_write(base,blob)
    from unicorn.arm_const import UC_ARM_REG_SP
    cpu.reg_write(UC_ARM_REG_SP,base+0xf000)
    cpu.mem_map(fb,0xaa000)
    cpu.mem_write(fb+691200,b'GUARD')
    cpu.reg_write(UC_ARM_REG_R0,fb);cpu.reg_write(UC_ARM_REG_R1,value)
    cpu.reg_write(UC_ARM_REG_LR,base+0xc001)
    cpu.emu_start(base+1,base+0xc000,count=900000)
    assert cpu.reg_read(UC_ARM_REG_PC)==base+0xc000
    expected=np.frombuffer(lut,'u1').reshape(16,4)[pairs].reshape(480,360,4)
    expected[262:270,195:195+min(145,value),:]=np.frombuffer(lut,'u1').reshape(16,4)[10]
    assert bytes(cpu.mem_read(fb,691205))==expected.tobytes()+b'GUARD'
    print('EARLY-FRAME-PASS',value,len(blob))
(p/'early-frame.thumb').write_bytes(blob)
