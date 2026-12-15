"""Reuse the completed v4z build directory, with an explicit new output tag.
Run inside linux3 on the host. No boot files or camera access.
"""
from pathlib import Path
import argparse,base64,hashlib,re,sys
from guest import run
here=Path(__file__).resolve().parent
root=here.parents[1]
config="53ae3f643693acd18e16f25683af2125e9cb5501c35a57f70ffb0b12bb32d4ed"
sources=("z50_h264_linux3.c","z50_banks.h","z50_media_uapi.h")
def cmd(s,t=60):return run(s,t).decode(errors="replace").strip().removeprefix("# ").strip()
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--build",metavar="TAG",help="rebuild after successful v4z and local acceptance, otherwise check only")
    args=ap.parse_args()
    if args.build and not re.fullmatch("[a-z0-9][a-z0-9-]{0,31}",args.build):ap.error("bad tag")
    if digest((root/"boot/kernel-linux3.config").read_bytes().replace(b"\r\n",b"\n"))!=config:raise RuntimeError("config changed")
    out="/w/linux3-out"
    src="/w/r76-src/drivers/soc"
    if cmd("sha256sum "+out+"/.config").split()[0]!=config:raise RuntimeError("different VM configuration")
    if cmd("arm-none-eabi-gcc -dumpfullversion")!="16.1.0":raise RuntimeError("different compiler")
    local={f:(root/"kernel"/f).read_bytes().replace(b"\r\n",b"\n") for f in sources}
    changed=[f for f in sources if cmd("sha256sum "+src+"/"+f).split()[0]!=digest(local[f])]
    print("Different:",changed)
    status=cmd("if pidof make >/dev/null; then echo busy; elif test -s /w/linux3.exit && test $(cat /w/linux3.exit) = 0 && grep -qx BUILD_OK /w/linux3.log && test -s /w/linux3-out/vmlinux; then echo ready; else echo incomplete; fi")
    print("Kernel cache:",status)
    if not args.build:return
    if status!="ready":raise RuntimeError("wait for the initial build")
    if not (here/"Image").is_file() or "PASS click-z" not in (here/"smoke.txt").read_text(errors="replace"):raise RuntimeError("v4z tests pending")
    if not changed:raise RuntimeError("driver inputs unchanged")
    base="/w/h264-"+args.build
    cmd("mkdir "+base+" && cd "+src+" && cp "+" ".join(sources)+" "+base+"/")
    for f in changed:
        tmp=base+"/"+f+".new"
        content=base64.b64encode(local[f]).decode()
        for i in range(0,len(content),768):
            cmd("echo "+content[i:i+768]+" | base64 -d >>"+tmp)
        if cmd("sha256sum "+tmp).split()[0]!=digest(local[f]):raise RuntimeError(f)
    for f in changed:cmd("mv "+base+"/"+f+".new "+src+"/"+f)
    # Keep the original tree, absolute paths, compiler flags and timestamps.
    # Do not touch .config or run olddefconfig here.
    make="cd /w/r76-src && export ARCH=arm CROSS_COMPILE=arm-none-eabi- KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z && make O=/w/linux3-out -j3 Image >"+base+"/build.log 2>&1 && cd /w/linux3-out && cp arch/arm/boot/Image System.map .config drivers/soc/z50_h264_linux3.o "+base+"/ && cd "+base+" && sha256sum Image System.map .config z50_h264_linux3.o >sha256; echo $? >"+base+"/exit; sync"
    print(cmd("setsid sh -c '"+make+"' </dev/null >"+base+"/console 2>&1 & echo PID=$!"))
    print("Inspect",base,"in guest. No packaging or installation.")
if __name__=="__main__":main()
