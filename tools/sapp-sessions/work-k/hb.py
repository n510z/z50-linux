import capstone,struct,sys
d=open(r'Z:\proshivka\mv10\evidence\camera\HWBOOT-4-2026-11-14.BIN','rb').read();B=0x10000000
mode = capstone.CS_MODE_ARM if len(sys.argv)>3 and sys.argv[3]=='arm' else capstone.CS_MODE_THUMB
mt=capstone.Cs(capstone.CS_ARCH_ARM,mode)
a=int(sys.argv[1],16); e=int(sys.argv[2],16)
for x in mt.disasm(d[a-B:e-B],a):
    s=f'{x.address:08x} {x.mnemonic} {x.op_str}'
    if x.mnemonic.startswith('ldr') and '[pc' in x.op_str and '#' in x.op_str:
        try:
            imm=int(x.op_str.split('#')[-1].rstrip(']'),16)
            t=((x.address+4)&~3)+imm if mode==capstone.CS_MODE_THUMB else x.address+8+imm
            s+=f'  ; ={struct.unpack_from("<I",d,t-B)[0]:#x}'
        except: pass
    print(s)
