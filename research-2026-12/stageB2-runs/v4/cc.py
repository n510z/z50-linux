from pathlib import Path
import subprocess as sp,os,sys
os.chdir(Path(__file__).resolve().parent)
os.environ.update(TEMP=str(Path('cache').resolve()),TMP=str(Path('cache').resolve()),ZIG_GLOBAL_CACHE_DIR=str(Path('cache').resolve()))
zig='ziglang/zig.exe'
inc='ziglang/lib/libc/include/'
cc=[zig,'-cc1','-triple','armv7-unknown-linux-gnueabi','-target-cpu','generic','-target-feature','-neon','-target-feature','-vfp2','-target-feature','-vfp3','-target-feature','-vfp4','-target-feature','+hwdiv-arm','-target-feature','+soft-float','-target-feature','+soft-float-abi','-mfloat-abi','soft','-target-abi','aapcs-linux','-O2','-Iinclude','-isystem','ziglang/lib/include']
for d in ['arm-linux-gnueabi','generic-glibc','arm-linux-any','any-linux-any']:cc+=['-isystem',inc+d]
if len(sys.argv)==1:
 sp.run(cc+['-emit-pch','-x','c-header','headers.c','-o','headers.pch'],check=True)
else:
 for name in sys.argv[1:]:
  src=Path('../../userspace/quick')/(name+'.c')
  sp.run(cc+['-emit-obj','-Wall','-Werror','-include-pch','headers.pch','-fno-validate-pch',str(src),'-o',name+'.o'],check=True)
  libs=['libXft.so.2'] if name in ('quick','media','reader') else ['libXtst.so.6','libXdamage.so.1']
  if name=="keys":libs=["libXft.so.2","libXtst.so.6"]
  sp.run([zig,'ld.lld','-m','armelf_linux_eabi','-s','-z','noexecstack','--dynamic-linker=/lib/ld-linux.so.3','-o',name,name+'.o','libX11.so.6',*libs,'libc.so.6','ld-linux.so.3'],check=True)


