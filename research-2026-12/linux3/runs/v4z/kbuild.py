"""Use scratch overlay only. No writes to the Alpine backing images or the card."""
import threading,http.server,hashlib
from pathlib import Path
from guest import run
root=Path(__file__).resolve().parents[2]
dir=root/'runs/v4z'
source=(root/'tools/build_linux3_kernel_vm.sh').read_text()
script=source[source.index('# 2. Patch'):source.index('# 4. Merge')].replace('/w/linux-6.1.176','/w/r76-src')
script=script.replace("    new =", "    new =")
setup="""set -eu
SRC=/w/r76-src
OUT=/w/linux3-out
cp /w/r87-sdhci-milbeaut.c "$SRC/drivers/mmc/host/sdhci-milbeaut.c"
sed -i '/^obj-y += z50_h264_platform.o/d; /^obj-y += z50_h264_regs.o$/d' "$SRC/drivers/soc/Makefile"
sed -i '317s/z50_wait_ms(200)/z50_wait_ms(20)/;319s/z50_wait_ms(300)/z50_wait_ms(30)/;321s/z50_wait_ms(1500)/z50_wait_ms(150)/' "$SRC/arch/arm/mach-milbeaut/z50-stages.c"
"""
cmd=source[source.index("export ARCH=arm"):source.index('cp /tmp/r102.config')]
cmd+="""cp /tmp/target.config "$OUT/.config"
make -C "$SRC" O="$OUT" olddefconfig
diff -u /tmp/target.config "$OUT/.config" | head -40
make -C "$SRC" O="$OUT" -j3 drivers/soc/z50_h264_linux3.o drivers/soc/z50_h264_regs.o drivers/soc/z50_gevg_linux3.o drivers/soc/z50_gevg_blit.o
echo DRIVER_OK
make -C "$SRC" O="$OUT" -j3 Image
sha256sum "$OUT"/arch/arm/boot/Image
echo BUILD_OK
"""
files={'kernel.sh':(setup+script+cmd).encode(),'target.config':(root/'boot/kernel-linux3.config').read_bytes().replace(b'\r\n',b'\n')}
for n in ['z50_h264_regs.h','z50_h264_regs.c','z50_gevg_fill.c','z50_gevg_fill.h','z50_gevg_submit.h','z50_gevg_submit.c','z50_banks.h','z50_h264_linux3.c','z50_media_uapi.h','z50_gevg_blit.c','z50_gevg_blit.h','z50_gevg_linux3.c']:
    f=root/'kernel'/n
    if not f.exists():f=root.parent/'линукс/kernel'/n
    files[n]=f.read_bytes().replace(b'\r\n',b'\n')
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b=files.get(self.path[1:])
        if not b:return self.send_error(404)
        self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
server=http.server.HTTPServer(('127.0.0.1',8464),H)
threading.Thread(target=server.serve_forever,daemon=True).start()
(dir/'kernel.sh').write_bytes(files['kernel.sh'])
for name,data in files.items():
    run('cd /tmp && wget -qO '+name+' http://10.0.2.2:8464/'+name+" && echo '"+hashlib.sha256(data).hexdigest()+"  "+name+"' | sha256sum -c -")
server.shutdown()
print(run("setsid sh -c 'sh /tmp/kernel.sh >/w/linux3.log 2>&1; echo $? >/w/linux3.exit' </dev/null >/tmp/b.log 2>&1 & echo PID=$!"))
