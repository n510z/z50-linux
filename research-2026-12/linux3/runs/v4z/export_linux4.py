"""Export only compiler and kernel tree. No make calls."""
from pathlib import Path
import http.server,threading,hashlib,gzip,secrets,time,sys
from guest import run
dst=Path(__file__).resolve().parents[3]/"linux4"/"kit"
dst.mkdir(exist_ok=True)
secret=secrets.token_hex(18)
class H(http.server.BaseHTTPRequestHandler):
 def do_PUT(self):
    if self.path!="/"+secret or self.headers.get("transfer-encoding")!="chunked":return self.send_error(404)
    total=0
    with gzip.open(out,"wb",compresslevel=1) as f:
        while True:
            n=int(self.rfile.readline(60).strip(),16)
            assert 0<=n<2**24
            if n==0: break
            b=self.rfile.read(n)
            assert len(b)==n and self.rfile.read(2)==b"\r\n"
            f.write(b)
            if total>>26!=(total+n)>>26:print(name,total+n,flush=True)
            total+=n
    print(name,total,flush=True)
    self.send_response(201);self.end_headers()
 def log_message(self,*a):pass
with http.server.HTTPServer(("127.0.0.1",8465),H) as srv:
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 for name,body in [("alpine","bin sbin usr lib/ld-musl-x86_64.so.1 lib/libc.musl-x86_64.so.1 etc/alpine-release etc/os-release etc/passwd etc/group etc/profile etc/profile.d etc/shells etc/ssl/certs/ca-certificates.crt"),("sources","--exclude=.git w/r76-src w/linux3-out")]:
    out=dst/(name+".tar.gz.part")
    if out.with_suffix("").is_file():continue
    print(run("cd / && set -o pipefail && tar -cf - "+body+" | curl -fsS -H 'Expect:' -T - http://10.0.2.2:8465/"+secret,5000))
    out.replace(out.with_suffix(""))
 srv.shutdown()
print("EXPORTED")
