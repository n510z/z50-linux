"""Build the ARM speaker helper into the trusted init via a Go build overlay."""
from pathlib import Path
import json, os, subprocess, hashlib

def overlay(root):
    out=root/'runs/v4z'
    zig=root/'runs/v4/ziglang/zig.exe'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(root/'runs/v4/cache'))
    def run(*args):
        subprocess.run([zig,*args],cwd=out,env=env,check=True)
    run('-cc1','-triple','armv7-unknown-linux-gnueabi','-target-cpu','cortex-a7',
        '-target-feature','-neon','-target-feature','+soft-float','-target-feature','+soft-float-abi',
        '-mfloat-abi','soft','-target-abi','aapcs-linux','-ffreestanding','-fno-builtin','-O2',
        '-emit-obj','-o','speaker31.o',root/'tools/audio31/speaker31.c')
    run('ld.lld','-m','armelf_linux_eabi','-static','-e','_start','-s','-z','noexecstack',
        '-o','speaker31','speaker31.o')
    data=(out/'speaker31').read_bytes()
    if data[:6]!=b'\x7fELF\x01\x01' or data[18:20]!=b'\x28\0' or len(data)>32768:
        raise ValueError('Invalid speaker ARM image')
    print('Z50 PCM helper SHA256',hashlib.sha256(data).hexdigest(),flush=True)
    image=out/'speaker31_image_linux.go'
    image.write_text('package main\nvar speakerImage31 = []byte{'+','.join(map(str,data))+'}\n',encoding='ascii')
    spec=out/'overlay31.json'
    spec.write_text(json.dumps({'Replace':{str(root/'initrd-src'/image.name):str(image)}}),encoding='ascii')
    return '-overlay='+str(spec)
