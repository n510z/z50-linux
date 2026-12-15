"""Thumb/ARM pc-relative ldr users of literal words in [lo,hi), with following code."""
import struct, sys, capstone
B=0x10020000; d=open('eg.bin','rb').read()
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16); n=int(sys.argv[3]) if len(sys.argv)>3 else 24
mt=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB)
lits=[o for o in range(0,len(d)-3,4) if lo<=struct.unpack_from('<I',d,o)[0]<hi]
for L in lits:
    v=struct.unpack_from('<I',d,L)[0]
    for o in range(max(0,L-4096),L,2):
        h=struct.unpack_from('<H',d,o)[0]
        t=None
        if h>>11==0b01001: t=((o+4)&~3)+(h&0xff)*4
        elif h&0xff7f==0xf85f:
            h2=struct.unpack_from('<H',d,o+2)[0]; imm=h2&0xfff
            t=((o+4)&~3)+(imm if h&0x80 else -imm)
        if t==L:
            ins=list(mt.disasm(d[o:o+n*4],B+o))[:n]
            print(f'== lit {v:#x} at {B+L:#x} used at {B+o:#x}')
            print('   '+' | '.join(f'{x.mnemonic} {x.op_str}' for x in ins))
