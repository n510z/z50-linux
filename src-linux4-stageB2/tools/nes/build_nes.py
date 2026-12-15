"""Build pinned FCEUmm with the same soft-float ABI and display as the SNES player."""
from pathlib import Path
import concurrent.futures, hashlib, os, re, shutil, subprocess, tarfile
here=Path(__file__).resolve().parent

def build_nes(tmp,cc,zig):
    archive=here/'fceumm.tar.gz'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!='32d447fa09d422c86d4c9bf67beca8baed0a406bf206e8343843a8e79c30ab85':
        raise ValueError('FCEUmm source hash')
    with tarfile.open(archive) as t:
        t.extractall(tmp/'nes-src',members=(m for m in t if m.isfile()),filter='data')
    src=Path('nes-src/src')
    driver=src/'drivers/libretro'
    lib=driver/'libretro-common'
    mk=Path('nes-src/Makefile.common').read_text()
    parts=sorted(src.glob('boards/*.c'))+sorted(src.glob('input/*.c'))
    main=mk[mk.index('$(CORE_DIR)/drivers/libretro/libretro.c'):mk.index('ifeq ($(HAVE_HDPACK)')]
    parts.extend(src/p for p in re.findall(r'\$\(CORE_DIR\)/([-\w./]+\.c)',main))
    parts.extend(lib/p for p in re.findall(r'\$\(LIBRETRO_COMM_DIR\)/([-\w./]+\.c)',mk[mk.index('ifneq ($(STATIC_LINKING)'):]))
    # Late frames still run the 6502, PPU, APU and controller poll.
    code=driver/'libretro.c'
    data=code.read_text(encoding='utf8')
    call='retro_run_blit(gfx);'
    assert data.count(call)==1
    code.write_text('extern int z50_nes_video(void);\n'+data.replace(call,'if (z50_nes_video()) '+call),encoding='utf8')
    queue=Path('audio_queue31.h').read_text()
    assert 'CAP31=1280' in queue
    Path('nes_queue.h').write_text(queue.replace('CAP31=1280','CAP31=3840').replace('16020','48000').replace('SNES','NES'))
    front=Path('nes_front.c')
    shutil.copyfile(here/'front.c',front)
    flags=['-I'+p.as_posix() for p in (driver,lib/'include',src,src/'input',src/'boards')]
    flags+='-D__LIBRETRO__ -DPATH_MAX=1024 -DFCEU_VERSION_NUMERIC=9900 -DFRONTEND_SUPPORTS_RGB565 -DLSB_FIRST -DLOCAL_LE=1 -DHAVE_NO_LANGEXTRA -DNDEBUG -std=gnu11 -O3 -tune-cpu cortex-a7 -fwrapv -fcommon -relaxed-aliasing -ffunction-sections -fdata-sections -I.'.split()
    def one(path):
        obj=path.as_posix().replace('/','_')+'.o'
        extra=['-include','headers.c','-Wall','-Werror'] if path==front else ['-D_GNU_SOURCE','-Wno-deprecated-non-prototype']
        subprocess.run(cc+flags+extra+['-emit-obj',str(path),'-o',obj],check=True)
        return obj
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(6,os.cpu_count() or 2)) as pool:
        objs=list(pool.map(one,[front]+parts))
    subprocess.run([zig,'ld.lld','-m','armelf_linux_eabi','--gc-sections','-s','-z','noexecstack',
        '--dynamic-linker=/lib/ld-linux.so.3','-o','nes',*objs,'libX11.so.6','libXft.so.2','libXtst.so.6',
        'libm.so.6','libgcc.a','libc.so.6','ld-linux.so.3'],check=True)
    print('NES-ARM-PASS',len(parts),flush=True)
