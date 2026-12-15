"""Build the optional Mega Drive and NES player with the 33B.2 ARM soft-float SDK."""
from pathlib import Path
import concurrent.futures, hashlib, os, shutil, subprocess, sys, tarfile, tempfile, zipfile
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'tools'))
from retro1.lang27 import english,strings
strings['Ядро  ·  PicoDrive']='Core  ·  PicoDrive'

strings['Ядро  ·  FCEUmm']='Core  ·  FCEUmm'
from nes.build_nes import build_nes

def prepare(tmp):
    for path in ('runs/v4/zig.whl','kit/include.zip'):
        with zipfile.ZipFile(root/path) as z:
            for n in z.namelist():
                if path.endswith('zip') or n=='ziglang/zig.exe' or n.startswith(('ziglang/lib/include/','ziglang/lib/libc/include/')):
                    z.extract(n,tmp)
    for n in ['headers.c','libX11.so.6','libXtst.so.6','libXft.so.2','libc.so.6','ld-linux.so.3']:
        shutil.copyfile(root/'runs/v4'/n,tmp/n)
    for n in ['libgcc.a','libm.so.6','pacing34.h','audio_queue31.h']:
        shutil.copyfile(root/'tools/retro1/snes'/n,tmp/n)
    (tmp/'cache').mkdir(exist_ok=True)
    for name,dest,pin in [
        ('picodrive',tmp/'src','41536fa3292ee8703baf6e2fe22812ed2a6ac4cf400538e5d275de9be43ebf4e'),
        ('emu2413',tmp/'src/pico/sound/emu2413','a0b08f36fac29ff80393f9bf421bdf05d4d2b58731740a34c7147b4d39ec7ed4')]:
        archive=here/(name+'.tar.gz')
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=pin:raise ValueError(name)
        with tarfile.open(archive) as t:
            t.extractall(dest,members=(m for m in t if m.isfile()),filter='data')

def compile_arm(tmp):
    os.chdir(tmp)
    env=(root/'runs/v4/cc.py').read_text()
    ns={'os':os,'Path':Path}
    exec(env[env.index('os.environ.update'):env.index('if len(sys.argv)')],ns)
    cc,zig=ns['cc'],ns['zig']
    for path in (root/'userspace/quick').glob('*.h'):shutil.copyfile(path,tmp/path.name)
    shutil.copyfile(here/'md.c',tmp/'md.c')
    shutil.copyfile(here/'md_tune.h',tmp/'md_tune.h')
    menu=(here/'menu.c').read_text(encoding='utf8')
    for name,src in [('retro',english(menu)),('retro-ru',menu)]:
        (tmp/(name+'.c')).write_text(src,encoding='utf8')
    paths={
      'pico':'pico cart state memory sek z80if videoport draw2 draw mode4 misc eeprom patch media sms',
      'pico/cd':'mcd memory sek cdc cdd cd_image cd_parse gfx gfx_dma misc pcm megasd',
      'pico/pico':'pico memory xpcm',
      'pico/carthw':'carthw eeprom_spi',
      'pico/carthw/svp':'svp memory ssp16',
      'pico/sound':'sound resampler sn76496 ym2612 ym2413 vgm mix',
      'pico/32x':'32x memory draw sh2soc pwm','cpu/sh2':'sh2 mame/sh2pico',
      'cpu/fame':'famec','cpu/cz80':'cz80','cpu/drc':'cmn',
      'zlib':'adler32 crc32 inffast inflate inftrees zutil gzio deflate trees',
      'unzip':'unzip'}
    sources=['src/'+p+'/'+n+'.c' for p,stems in paths.items() for n in stems.split()]
    common=['-std=gnu11','-fwrapv','-fcommon','-relaxed-aliasing','-ffunction-sections','-fdata-sections','-I.']
    core=['-Isrc','-Isrc/zlib','-DEMU_F68K','-D_USE_CZ80','-DNDEBUG','-O3','-tune-cpu','cortex-a7']
    def one(src):
        obj=src.replace('/','_')+'.o'
        flags=common.copy()
        if src.startswith('src/'):
            flags+=core+['-D_GNU_SOURCE','-Wno-deprecated-non-prototype']
        else:
            if src=='md.c':flags+=core
            flags+=['-include','headers.c','-Wall','-Werror']
        subprocess.run(cc+flags+['-emit-obj',src,'-o',obj],check=True)
        return obj
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(6,os.cpu_count() or 2)) as pool:
        objs=list(pool.map(one,sources))
    for app in ('retro','retro-ru','md'):
        parts=[one(app+'.c')]+(objs if app=='md' else [])
        subprocess.run([zig,'ld.lld','-m','armelf_linux_eabi','--gc-sections','-s','-z','noexecstack',
            '--dynamic-linker=/lib/ld-linux.so.3','-o',app,*parts,'libX11.so.6','libXft.so.2','libXtst.so.6',
            'libm.so.6','libgcc.a','libc.so.6','ld-linux.so.3'],check=True)
    print('MD-ARM-PASS',flush=True)
    build_nes(tmp,cc,zig)

import base64, gzip, io, struct, zlib
from stage_b_export import manifest,digest,PAYLOAD
import build_v4z as b

def package(tmp,dest):
    source=root/'release'
    hashes=manifest(source/'SHA256.txt')
    with zipfile.ZipFile(source/'Z50-33B2-from-33B.zip') as z:
        files={n:z.read(n) for n in PAYLOAD}
    if hashes!={n:digest(data) for n,data in files.items()}:raise ValueError('33B2 checksum')
    player='RETRO/PLAYER.TGZ'
    old=files[player]
    buf=io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(old)) as src,tarfile.open(mode='w',fileobj=buf) as out:
        for m in src:
            out.addfile(m,src.extractfile(m) if m.isfile() else None)
        for name,path,mode in [('nes',tmp/'nes',0o755),('licenses/fceumm',tmp/'nes-src/Copying',0o644),
                               ('md',tmp/'md',0o755),('licenses/picodrive',tmp/'src/COPYING',0o644),
                               ('licenses/emu2413',tmp/'src/pico/sound/emu2413/LICENSE',0o644)]:
            t=tarfile.TarInfo(name)
            t.mode=mode
            t.size=path.stat().st_size
            with path.open('rb') as f:out.addfile(t,f)
    files[player]=gzip.compress(buf.getvalue(),6,mtime=0)
    assert len(files[player])<8<<20
    script='etc/z50-desktop/mount.sh'
    ram=files['INITRD.GZ']
    before={n:data for n,_,data in b.records(gzip.decompress(ram))}
    body=before[script].decode()
    for app,start,end in [('retro',"opt/z50/retro <<'ARM_EOF'\n",'ARM_EOF\n'),('retro-ru',"opt/z50/retro.ru <<'Z50_RU'\n",'Z50_RU\n')]:
        assert body.count(start)==1
        i=body.index(start)+len(start)
        j=body.index(end,i)
        body=body[:i]+base64.encodebytes((tmp/app).read_bytes()).decode()+body[j:]
    start='if [ "$1" = SNES ]'
    assert body.count(start)==1 and digest(old) in body
    body=body.replace(digest(old),digest(files[player])).replace('[ ! -x snes25 ]','[ ! -x snes25 ] || [ ! -x md ] || [ ! -x nes ]')
    body=body.replace(start,'''if [ "$1" = NES ] && [ "$3" = fast ]; then
    exec "$dir/nes" "$2"
fi
if [ "$1" = SEGA ] && [ "$3" = fast ]; then
    exec "$dir/md" "$2"
fi
'''+start)
    ram=files['INITRD.GZ']=b.pack(ram,{script:body.encode()})
    after={n:data for n,_,data in b.records(gzip.decompress(ram))}
    assert before.keys()==after.keys() and [n for n in before if before[n]!=after[n]]==[script]
    k=(root/'runs/v4z/Image').read_bytes()
    assert digest(k)==manifest(root/'tools/v33B-SHA256.txt')['ZIMAGE'] and len(ram)<0xf00000
    d,l,s=[bytearray(files[n]) for n in ('Z50.DTB','LNXSTG.BIN','SAPP.BIN')]
    struct.pack_into('>I',d,0xf0,0xa8100000+len(ram))
    struct.pack_into('<I4s',l,0x1b8c,zlib.crc32(ram),ram[:4])
    b.patch_chain(d,ram,l,s)
    b.check_stage(k,ram,s,l,d)
    files.update({'Z50.DTB':d,'LNXSTG.BIN':l,'SAPP.BIN':s})
    dest.mkdir(parents=True,exist_ok=True)
    for n,data in files.items():
        (tmp/'boot'/n).parent.mkdir(parents=True,exist_ok=True)
        (tmp/'boot'/n).write_bytes(data)
    output=dest/'Z50-RETRO3-from-33B2.zip'
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for n,data in files.items():z.writestr(n,data)
    with zipfile.ZipFile(output) as z:
        assert z.namelist()==list(PAYLOAD) and all(z.read(n)==files[n] for n in PAYLOAD)
    (dest/'SHA256.txt').write_text(''.join(digest(data)+'  '+n+'\n' for n,data in files.items()),encoding='ascii')
    print(output,flush=True)
    return output

def main():
    import datetime
    dest=root/'sega-builds'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    old=Path.cwd()
    with tempfile.TemporaryDirectory(prefix='z50-md-') as d:
        tmp=Path(d)
        try:
            prepare(tmp)
            compile_arm(tmp)
            package(tmp,dest)
            subprocess.run([sys.executable,'-B',root/'tools/test_early2_initrd.py',tmp/'boot'],check=True)
        finally:
            os.chdir(old)
    print('RETRO-BUILD-PASS',dest)

if __name__=='__main__':
    main()
