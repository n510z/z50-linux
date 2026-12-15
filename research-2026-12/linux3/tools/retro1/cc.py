"""Compile only the Retro frontend. Uses the same ABI as Quick."""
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
sp.run(cc+['-emit-obj','-Wall','-Werror','-include-pch','headers.pch','-fno-validate-pch',
           '../../userspace/quick/retro.c','-o',str(out/'retro.o')],check=True)
sp.run([zig,'ld.lld','-m','armelf_linux_eabi','-s','-z','noexecstack','--dynamic-linker=/lib/ld-linux.so.3',
        '-o',str(out/'retro'),str(out/'retro.o'),'libX11.so.6','libXft.so.2','libXtst.so.6','libc.so.6','ld-linux.so.3'],check=True)
print('RETRO-ARM-PASS')
