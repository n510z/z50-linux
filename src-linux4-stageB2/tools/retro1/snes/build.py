"""Pinned non-commercial Snes9x 2005, ARM EABI soft float, no SDL or C++."""
from pathlib import Path
import concurrent.futures as futures
import gzip, hashlib, io, os, re, subprocess as sp, tarfile, sys

here=Path(__file__).resolve().parent
root=here.parents[2]
kit=here/'snes9x2005.tar.gz'
pins={'snes9x2005.tar.gz':'ed988a94a83ac67c2f8afa89dd7d444e61dc2f47ab9e4c75d8c90a46ce779975',
      'libm.so.6':'8fb6ed088476bc096a524553e97cc5a6dc288d1db0cfe8114526833b214ff868',
      'libgcc.a':'af532ab6d4423f8f1336322d62c210b712e9e9d62dc9bf1feda694d93685cf2d'}
def verify():
    for n,h in pins.items():
        if hashlib.sha256((here/n).read_bytes()).hexdigest()!=h:raise RuntimeError(n)
def sources(dst):
    verify()
    with tarfile.open(kit) as t:
        for e in t:
            if not e.isfile():continue
            p=dst/Path(*Path(e.name).parts[1:])
            if not p.resolve().is_relative_to(dst.resolve()):raise ValueError(e.name)
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(t.extractfile(e).read())
    flags=(dst/'Makefile.common').read_text()
    names=re.findall(r'\$\(CORE_DIR\)/(\w+\.c)',flags)
    names.remove('apu_blargg.c')
    assert len(names)==34 and len(set(names))==34, names
    # Preserve SPC700 timing without spending cycles on a missing playback PCM.
    p=dst/'libretro.c'
    src=p.read_text(encoding='utf8')
    assert src.count('   audio_upload_samples();')==2
    # Stage A: mix at 16020 Hz (half of 32040); the speaker path is 16 kHz mono.
    src,matched=re.subn(r'(?m)^#define[ \t]+AUDIO_SAMPLE_RATE[ \t]+32040[ \t]*$',
                        '#define AUDIO_SAMPLE_RATE 16020',src)
    if matched != 1:
        raise RuntimeError('Expected one Snes9x source definition of AUDIO_SAMPLE_RATE at 32040 Hz')
    p.write_text('extern int z50_pcm_enabled(void);\n'+src.replace('   audio_upload_samples();','   if (z50_pcm_enabled()) audio_upload_samples();'),encoding='utf8')
    # time_t is 32 bits in this ABI, but the SRAM slot occupies 8 bytes.
    rtc=dst/'source/srtc.c'
    body=rtc.read_bytes()
    slot=b'&Memory.SRAM [s + 5 + MAX_RTC_INDEX]'
    save=b'memcpy('+slot+b', &rtc.system_timestamp, 8);'
    load=b'memcpy(&rtc.system_timestamp, '+slot+b', 8);'
    assert body.count(save)==body.count(load)==1
    body=body.replace(save,b'memset('+slot+b', 0, 8); '+save.replace(b', 8);',b', sizeof(rtc.system_timestamp));'))
    rtc.write_bytes(body.replace(load,load.replace(b', 8);',b', sizeof(rtc.system_timestamp));')))
    return [here/'front.c' ,p]+[dst/'source'/name for name in names]

def package(out):
    base=root/'kit/retro/PLAYER.TGZ'
    with tarfile.open(base) as old, (out/'PLAYER.TGZ').open('wb') as f, gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6) as z, tarfile.open(fileobj=z,mode='w') as t:
        for member in old:
            t.addfile(member,old.extractfile(member) if member.isfile() else None)
        for name,data,mode in [('snes25',(out/'snes25').read_bytes(),0o755),('licenses/snes9x2005',(here/'COPYRIGHT.txt').read_bytes(),0o644)]:
            entry=tarfile.TarInfo(name)
            entry.mode=mode
            entry.size=len(data)
            t.addfile(entry,io.BytesIO(data))
    assert (out/'PLAYER.TGZ').stat().st_size<8<<20
    with tarfile.open(out/'PLAYER.TGZ') as t:
        for name in ('mednafen','snes25'):
            b=t.extractfile(name).read()
            assert b[:5]==b'\x7fELF\x01' and b[18:20]==b'\x28\0'

def run(cc,zig,out,syntax=False):
    dst=out/'snes-src'
    files=sources(dst)
    # ARM 0x41/0xc07. Schedule for A7 while preserving the tested soft-float ISA.
    cc=[x for x in cc if x!='-O2']+['-O3','-tune-cpu','cortex-a7']
    flags=['-I'+str(p) for p in (dst/'source',dst,dst/'libretro-common/include',root/'userspace/quick')]
    flags+=['-DLOAD_FROM_MEMORY','-DNDEBUG','-std=gnu11','-fwrapv','-fcommon','-relaxed-aliasing','-ffunction-sections','-fdata-sections']
    def one(src):
        obj=out/('snes-'+src.stem+'.o')
        extra=['-include','headers.c','-Wall','-Werror'] if src==files[0] else ["-D_GNU_SOURCE=1"]
        target=['-fsyntax-only'] if syntax else ['-emit-obj','-o',str(obj)]
        sp.run(cc+flags+extra+target+[str(src)],check=True)
        return str(obj)
    jobs=max(1,min(len(files),int(os.getenv('Z50_JOBS','0')) or os.cpu_count() or 1))
    with futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        objs=list(pool.map(one,files))
    if syntax:
        print('SNES-SYNTAX-PASS',len(files));return
    sp.run([zig,'ld.lld','-m','armelf_linux_eabi','--gc-sections','-s','-z','noexecstack',
        '--dynamic-linker=/lib/ld-linux.so.3','-o',str(out/'snes25'),*objs,
        'libX11.so.6',str(here/'libm.so.6'),str(here/'libgcc.a'),'libc.so.6','ld-linux.so.3'],check=True)
    package(out)
    print('SNES-ARM-PASS',len(files))
