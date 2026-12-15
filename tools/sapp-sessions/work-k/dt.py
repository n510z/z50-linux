import capstone,struct,sys,csv,bisect
d=open('eg.bin','rb').read();B=0x10020000
mt=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB)
a=int(sys.argv[1],16); e=int(sys.argv[2],16)
for x in mt.disasm(d[a-B:e-B],a):
    s=f'{x.address:08x} {x.mnemonic} {x.op_str}'
    if x.mnemonic.startswith('ldr') and '[pc' in x.op_str and '#' in x.op_str:
        try:
            imm=int(x.op_str.split('#')[-1].rstrip(']'),16); t=((x.address+4)&~3)+imm
            s+=f'  ; ={struct.unpack_from("<I",d,t-B)[0]:#x}'
        except: pass
    print(s)
