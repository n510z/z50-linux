"""Monitor the isolated VM, verify exports, assemble and test offline. Never installs on SD."""
from pathlib import Path
import hashlib,http.server,json,os,subprocess,sys,threading,time
from guest import run
d=Path(__file__).resolve().parent
root=d.parents[1]
os.chdir(root)
def cmd(s,t=90):return run(s,t).decode(errors='replace').strip()
def status():
    return cmd("tail -4 /w/linux3.log; grep -c '^  CC ' /w/linux3.log; if test -e /w/linux3.exit; then echo EXIT=$(cat /w/linux3.exit); fi")
def export():
    names={'Image':'arch/arm/boot/Image','kernel-linux3.config':'.config','System.map':'System.map','driver.o':'drivers/soc/z50_h264_linux3.o','kernel-build.log':'../linux3.log'}
    class H(http.server.BaseHTTPRequestHandler):
        def do_PUT(self):
            name=self.path[1:]
            if name not in names:return self.send_error(404)
            total=int(self.headers['content-length'])
            if not 0<total<=20000000:return self.send_error(413)
            buf=self.rfile.read(total)
            assert len(buf)==total
            (d/name).write_bytes(buf)
            self.send_response(201);self.end_headers()
    with http.server.HTTPServer(('127.0.0.1',8464),H) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        for name,src in names.items():
            h=cmd(f'cd /w/linux3-out && sha256sum {src} && curl --fail -s -T {src} http://10.0.2.2:8464/{name}',300).split()[0]
            assert h==hashlib.sha256((d/name).read_bytes()).hexdigest()
            print(name,h,flush=True)
        server.shutdown()
    assert (d/'kernel-linux3.config').read_bytes()==(root/'boot/kernel-linux3.config').read_bytes().replace(b'\r\n',b'\n')
    files=['z50_h264_linux3.c','z50_banks.h','z50_media_uapi.h']
    for f in files:
        assert cmd(f'sha256sum /w/r76-src/drivers/soc/{f}').split()[0]==hashlib.sha256((root/'kernel'/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    cmd('sync')
def test():
    for file,args,tag in [
        ('build.txt',['tools/build_v4z.py'],'ZIMAGE'),
        ('stage-test.txt',['tools/test_v4z.py','runs/v4z/release'],'BOOT-Z-PASS'),
        ('ramtest.txt',['tools/test_v4x_initrd.py','runs/v4z/release'],'INITRD-X-PASS'),
        ('smoke.txt',['runs/v4z/smoke.py'],'PASS click-z')]:
        with (d/file).open('wb') as out:
            proc=subprocess.run([sys.executable,'-B','-u',*args],stdout=out,stderr=subprocess.STDOUT)
        log=(d/file).read_text(errors='replace')
        print(file,proc.returncode,log[-400:],flush=True)
        assert not proc.returncode and tag in log
    print('V4Z OFFLINE PASS',flush=True)
if __name__=='__main__':
    if 'offline' not in sys.argv:
        while True:
            msg=status()
            print(time.strftime('%Y-%m-%d %H:%M:%S'),msg,flush=True)
            if 'EXIT=' in msg:
                assert 'EXIT=0' in msg and 'BUILD_OK' in msg, msg
                break
            time.sleep(120 if 'drivers/soc/z50_h264_linux3.o' not in msg else 30)
        export()
    test()
