"""Build the audio cost bench from the pinned Snes9x 2005 tarball used by linux4 snes25.
Same source list and z50_pcm_enabled patch as linux4/tools/retro1/snes/build.py.
x86: MinGW gcc -O3 (wall-clock proxy). ARM: zig clang, ARMv7 Cortex-A7, ARM state, soft float
(as snes25), linked static with a minimal libc (arm_libc.c) and linux4's pinned libgcc.a, for Unicorn.
usage: build_bench.py <out>"""
import hashlib
import os
import re
import subprocess as sp
import sys
import tarfile
from concurrent import futures
from pathlib import Path

HERE = Path(__file__).resolve().parent
L4 = Path(r"Z:\proshivka\linux4")
TAR = L4 / "tools/retro1/snes/snes9x2005.tar.gz"
PIN = "ed988a94a83ac67c2f8afa89dd7d444e61dc2f47ab9e4c75d8c90a46ce779975"
LIBGCC = L4 / "tools/retro1/snes/libgcc.a"
LIBGCC_PIN = "af532ab6d4423f8f1336322d62c210b712e9e9d62dc9bf1feda694d93685cf2d"
# Local copy of linux3/runs/v4/ziglang: zig cannot re-spawn itself from the VMware share.
ZIG = os.environ.get("Z50_ZIG", str(Path(os.environ["TEMP"]) / "zig013/zig.exe"))
GCC = Path(r"C:\msys64\mingw64\bin\gcc.exe")


def sources(dst):
    assert hashlib.sha256(TAR.read_bytes()).hexdigest() == PIN
    with tarfile.open(TAR) as t:
        for e in t.getmembers():
            if not e.isfile():
                continue
            p = dst / Path(*Path(e.name).parts[1:])
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(t.extractfile(e).read())
    names = re.findall(r'\$\(CORE_DIR\)/(\w+\.c)', (dst / 'Makefile.common').read_text())
    names.remove('apu_blargg.c')
    assert len(names) == 34 and len(set(names)) == 34, names
    p = dst / 'libretro.c'
    src = p.read_text(encoding='utf8')
    assert src.count('   audio_upload_samples();') == 2
    assert src.count('#define AUDIO_SAMPLE_RATE       32040') == 1
    src = src.replace('   audio_upload_samples();', '   if (z50_pcm_enabled()) audio_upload_samples();')
    src = src.replace('#define AUDIO_SAMPLE_RATE       32040',
                      '#ifndef AUDIO_SAMPLE_RATE\n#define AUDIO_SAMPLE_RATE       32040\n#endif')
    p.write_text('extern int z50_pcm_enabled(void);\n' + src, encoding='utf8')
    return [p] + [dst / 'source' / n for n in names]


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    assert hashlib.sha256(LIBGCC.read_bytes()).hexdigest() == LIBGCC_PIN
    files = sources(out / 'src')
    sp.run([sys.executable, '-B', str(HERE / 'tone8.py'), str(out)], check=True)
    work = out / 'src'
    inc = ['-I' + str(p) for p in (work / 'source', work, work / 'libretro-common/include', L4 / 'userspace/quick')]
    common = inc + ['-DLOAD_FROM_MEMORY', '-DNDEBUG', '-std=gnu11', '-fwrapv', '-fcommon', '-fno-strict-aliasing',
                    '-D_GNU_SOURCE=1', '-O3', '-w']
    zlib = Path(ZIG).parent / 'lib'
    # Same cc1 flags as linux4/runs/v4/cc.py + snes build.py (A7 tuning, soft float, no VFP/NEON).
    arm = [ZIG, '-cc1', '-triple', 'armv7-unknown-linux-gnueabi', '-target-cpu', 'cortex-a7',
           '-target-feature', '-neon', '-target-feature', '-vfp2', '-target-feature', '-vfp3',
           '-target-feature', '-vfp4', '-target-feature', '+hwdiv-arm', '-target-feature', '+soft-float',
           '-target-feature', '+soft-float-abi', '-mfloat-abi', 'soft', '-target-abi', 'aapcs-linux',
           '-ffunction-sections', '-fdata-sections', '-isystem', str(zlib / 'include')]
    for d in ('arm-linux-gnueabi', 'generic-glibc', 'arm-linux-any', 'any-linux-any'):
        arm += ['-isystem', str(zlib / 'libc/include' / d)]
    arm_common = [x.replace('-fno-strict-aliasing', '-relaxed-aliasing') for x in common]
    env = dict(os.environ, PATH=str(GCC.parent) + os.pathsep + os.environ['PATH'])
    x86 = [str(GCC)]

    def objs(tname, rate):
        d = out / f'obj-{tname}-{rate}'
        d.mkdir(exist_ok=True)
        cc = arm if tname == 'arm' else x86
        res = []
        for s in files:
            o = d / (s.stem + '.o')
            if not o.exists():
                if tname == 'arm':
                    sp.run([*arm, *arm_common, f'-DAUDIO_SAMPLE_RATE={rate}', '-emit-obj', str(s), '-o', str(o)],
                           check=True)
                else:
                    sp.run([*cc, *common, f'-DAUDIO_SAMPLE_RATE={rate}', '-c', str(s), '-o', str(o)], check=True, env=env)
            res.append(str(o))
        return res

    def link(tname, mode, rate, ob):
        if tname == 'x86':
            exe = out / f'bench-x86-m{mode}.exe'
            sp.run([*x86, *common, f'-DAUDIO_SAMPLE_RATE={rate}', f'-DMODE={mode}', str(HERE / 'bench.c'),
                    str(out / 'rom8.c'), *ob, '-o', str(exe)], check=True, env=env)
            return exe
        d = out / f'obj-arm-{rate}'
        extra = []
        for name, path in ((f'bench-m{mode}.o', HERE / 'bench.c'), ('rom8.o', out / 'rom8.c'),
                           ('libc.o', HERE / 'arm_libc.c')):
            o = d / name
            sp.run([*arm, *arm_common, f'-DAUDIO_SAMPLE_RATE={rate}', f'-DMODE={mode}', '-emit-obj', str(path), '-o', str(o)],
                   check=True)
            extra.append(str(o))
        exe = out / f'bench-arm-m{mode}'
        sp.run([ZIG, 'ld.lld', '-m', 'armelf_linux_eabi', '-static', '-e', '_start', '--gc-sections',
                '-z', 'noexecstack', '-o', str(exe), *extra, *ob, str(LIBGCC)], check=True)
        return exe

    plan = [('x86', 0, 32040), ('x86', 1, 32040), ('x86', 2, 16020),
            ('arm', 0, 32040), ('arm', 1, 32040), ('arm', 2, 16020)]
    only = os.environ.get('BENCH_ONLY')
    if only:
        plan = [p for p in plan if p[0] == only]
    groups = sorted({(t, r) for t, _, r in plan})
    with futures.ThreadPoolExecutor(max_workers=4) as pool:
        built = dict(zip(groups, pool.map(lambda g: objs(*g), groups)))
    for t, m, r in plan:
        print(link(t, m, r, built[(t, r)]))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
