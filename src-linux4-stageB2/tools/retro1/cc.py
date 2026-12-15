"""Build English and Russian versions of each desktop frontend. Uses the same ABI as Quick."""
from pathlib import Path
import os,subprocess as sp,sys
base=Path(__file__).resolve().parents[2]
v=base/'runs/v4'
out=base/'runs/retro1'
out.mkdir(exist_ok=True)
os.chdir(v)
code=(v/'cc.py').read_text()
code=code[code.index('os.environ.update'):code.index('if len(sys.argv)')]
exec(code)
sys.path.insert(0,str(base/'tools'))
from retro1.lang27 import english,apps
for name in apps:
    source=(base/'userspace/quick'/(name+'.c')).read_text(encoding='utf8')
    for app,body in [(name,english(source)),(name+'-ru',source)]:
        path=out/(app+'.c')
        path.write_text(body,encoding='utf8',newline='\n')
        sp.run(cc+['-emit-obj','-Wall','-Werror','-include-pch','headers.pch','-fno-validate-pch',
                   '-I../../userspace/quick',str(path),'-o',str(out/(app+'.o'))],check=True)
        sp.run([zig,'ld.lld','-m','armelf_linux_eabi','-s','-z','noexecstack','--dynamic-linker=/lib/ld-linux.so.3',
                '-o',str(out/app),str(out/(app+'.o')),'libX11.so.6','libXft.so.2','libXtst.so.6','libc.so.6','ld-linux.so.3'],check=True)
sys.path.insert(0,str(base/'tools/retro1/snes'))
import build as snes_build
snes_build.run(cc,zig,out)
print('RETRO-ARM-PASS')
