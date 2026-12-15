from pathlib import Path
qemu=Path(__file__).resolve().parents[2]/"kit/qemu/qemu-system-arm.exe"
def ent(name,b,mode=0o100644):
 n=name.encode()+b'\0'
 h=b'070701'+b''.join(b'%08X'%v for v in (99999,mode,0,0,1,0,len(b),0,0,0,0,len(n),0))
 return h+n+b'\0'*(-len(h+n)%4)+b+b'\0'*(-len(b)%4)
