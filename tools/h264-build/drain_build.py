import hashlib,http.server,threading,os,socket,time
from pathlib import Path
from guest import run
k=Path('линукс/kernel')
d=Path(__file__).parent
src={p.name:p.read_bytes().replace(b'\r\n',b'\n') for p in (k/'z50_h264_regs.c',k/'z50_h264_regs.h',k/'z50_h264_platform.c')}
digests={}
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  data=src.get(self.path[1:])
  if data is None:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_POST(self):
  name=self.path[1:]
  if name not in ('Image','zImage'):return self.send_error(404)
  length=int(self.headers.get('Content-Length',0))
  if not 1000000<=length<=8000000:return self.send_error(400)
  data=self.rfile.read(length)
  if len(data)!=length:return self.send_error(400)
  (d/('completed-'+name+'.bin')).write_bytes(data)
  digests[name]=hashlib.sha256(data).hexdigest()
  self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',8464),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
def cmd(s,t=120):
 result=run(s,t).decode(errors='replace')
 print(result[-1300:],flush=True);return result
for name,data in src.items():
 dest='/w/r76-src/drivers/soc/'+name
 cmd(f'wget -qO /tmp/{name} http://10.0.2.2:8464/{name} && echo "{hashlib.sha256(data).hexdigest()}  /tmp/{name}" | sha256sum -c - && cp /tmp/{name} {dest}')
cmd("set -e; cd /w/r76-src; mount --bind /w/r87-sdhci-milbeaut.c drivers/mmc/host/sdhci-milbeaut.c; grep -F z50_h264_regs.o drivers/soc/Makefile; export ARCH=arm CROSS_COMPILE=arm-none-eabi- KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=builder KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-11-22T00:00:00Z; make O=/w/r85-wifi-out -j3 zImage > /tmp/pd-final.log 2>&1 || { tail -30 /tmp/pd-final.log; exit 1; }; tail -9 /tmp/pd-final.log; grep -w z50_codec_pd1_submit /w/r85-wifi-out/System.map; sync",1800)
