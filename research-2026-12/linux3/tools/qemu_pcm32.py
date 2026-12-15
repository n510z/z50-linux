"""Isolated diagnostic, boot archived ARM v29 and inject a capture sink. No card or camera."""
from pathlib import Path
import os,sys,subprocess as sp,shutil,re
root=Path(__file__).resolve().parents[2]
kit=root/'linux4';d=root/'linux3/runs/audio32';v=kit/'runs/v4'
sys.path[:0]=[str(kit/'runs/v3d'),str(kit/'tools/audio31')]
from lab import ent,qemu
from tone32 import tone
os.chdir(d)
if '--prepare' in sys.argv:
    shutil.copyfile(kit/'initrd-src/speaker31_linux.go','service.go')
    cache=d/'cache'
    cache.mkdir(exist_ok=True)
    go=kit/'work/go'
    env=dict(os.environ,TMP=str(d),TEMP=str(d),GOOS='linux',GOARCH='arm',GOARM='7,softfloat',CGO_ENABLED='0',GOENV='off',GOTOOLCHAIN='local',GOROOT=str(go),GOPATH=str(d/'gopath'),GOCACHE=str(cache),GOTMPDIR=str(d),GOTELEMETRY='off',GOMAXPROCS='4')
    sp.run([go/'bin/go.exe','build','-trimpath','-ldflags=-s -w','-o','audio-check','service.go','check.go'],env=env,check=True)
if '--cc' in sys.argv:
    os.chdir(v)
    code=Path('cc.py').read_text()
    scope={};exec(code[code.index("zig='ziglang"):code.index('if len(sys.argv)')],scope)
    cc,zig=scope["cc"],scope["zig"]
    os.environ.update(TEMP=str(d),TMP=str(d),ZIG_GLOBAL_CACHE_DIR=str(d/'cache'))
    for n in ('feed','alsa'):
        obj=d/(n+'.o')
        sp.run(cc+['-I../../userspace/quick','-include','headers.c','-emit-obj','-o',obj,str(d/(n+'.c'))]+(['-mrelocation-model','pic','-pic-level','2'] if n=='alsa' else []),check=True)
        sp.run([zig,'ld.lld','-m','armelf_linux_eabi','-s','-z','noexecstack','-o',d/n,obj,'libc.so.6','ld-linux.so.3']+(['-shared'] if n=='alsa' else ['--dynamic-linker=/lib/ld-linux.so.3']),check=True)
    os.chdir(d)
if '--skip' in sys.argv:sys.exit()
h=(kit/'runs/v4z/harness.py').read_text().replace("kind=sys.argv[1]","kind='audio32'")
h=h.replace("'../","'"+(kit/'runs').as_posix()+"/").replace('"../','"'+(kit/'runs').as_posix()+'/')
h=h.replace("bytes(rom),0o100644","tone(),0o100644")
h=h[:h.index("   $B sleep 3\n   echo 'move 5")] + r'''   $B sleep 2
   export DISPLAY=:0 HOME=/home/desktop XDG_RUNTIME_DIR=/run/user/1000
   /audio-check >/run/audio.log 2>&1 &
   for i in $($B seq 1 40); do [ -S "$root/run/z50-control/pcm31" ] && break; $B sleep .25; done
   $B cat /run/audio.log
   $B cp /feed "$root/tmp/feed"
   $B cp /sintel "$root/tmp/sintel"
   $B chmod 755 "$root/tmp/feed"
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /tmp/feed /tmp/sintel && echo MOV-FEED-PASS || echo MOV-FAIL
   $B sleep 1
   $B cat /run/audio.log
   $B cp /snes25 "$root/opt/z50/snes-probe"
   $B chmod 755 "$root/opt/z50/snes-probe"
   $B cp /test25.sfc "$root/tmp/test25.sfc"
   $B mkdir -p "$root/dev/snd" "$root/tmp/probe"
   $B touch "$root/dev/snd/pcmC0D0p"
   $B chmod 666 "$root/dev/snd/pcmC0D0p"
   $B cp /alsa "$root/tmp/probe/libasound.so.2"
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /usr/bin/env LD_LIBRARY_PATH=/tmp/probe /opt/z50/snes-probe /tmp/test25.sfc >/run/test25.log 2>&1 &
   probe=$!
   for i in $($B seq 1 40);do
     $B sleep 1
     if $B grep -q 'SNES ms=' /run/test25.log;then break;fi
     kill -0 "$probe" 2>/dev/null || break
   done
   kill "$probe" || true
   $B sleep 2
   $B cat /run/test25.log
   echo FINAL-32
   $B cat /run/audio.log
   echo X11-CHECK-END
''' + h[h.index('   $B poweroff -f\n) &'):]
extra0=b''.join(ent(f,Path(f).read_bytes(),0o100755) for f in ('feed','alsa','audio-check'))+ent('sintel',(d.parent/'audio30/SINTEL-MUSIC.MOV').read_bytes())
h=h.replace("extra=b''","extra=extra0")
h=h.replace('timeout=900','timeout=300')
exec(compile(h,'qemu-pcm32','exec'))
s=Path('audio32.log').read_text(errors='replace')
rows=re.findall(r'PCM32 n=(\d+) nz=(\d+) peak=(\d+) sign=(\d+)',s.split('FINAL-32')[-1])
print('streams',rows)
assert 'MOV-FEED-PASS' in s and len(rows)==4 and all(int(n)==5600 and int(nz)>100 for n,nz,_,_ in rows[:3])
assert int(rows[-1][1])>1000 and int(rows[-1][3])>100
print('PASS MOV x3 + v29 SNES actual core / PCM32 socket')
