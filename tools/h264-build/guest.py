import base64, gzip, hashlib, os, socket, sys, time, uuid
from pathlib import Path
def run(cmd, timeout=60):
    tag=uuid.uuid4().hex[:12].encode()
    buf=bytearray()
    with socket.create_connection(('127.0.0.1',4655),5) as s:
        s.settimeout(2)
        s.sendall(b'( '+cmd.encode()+b' ); echo '+tag+b'.$?\n')
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            try: part=s.recv(65536)
            except TimeoutError: continue
            if not part: break
            buf.extend(part)
            at=buf.find(tag+b'.',max(0,len(buf)-len(part)-64))
            if at>=0 and b'\n' in buf[at:]:
                rc=int(buf[at+len(tag)+1:].splitlines()[0])
                result=bytes(buf[:at]).replace(b'\r',b'')
                if rc: raise RuntimeError(result[-1500:])
                return result
    raise TimeoutError(buf[-600:])
if __name__=='__main__':
    if sys.argv[1]=='zimage':
        path='/w/r85-wifi-out/arch/arm/boot/zImage'
        result=run("echo 'DATA-BEGIN'; base64 "+path+"; echo DATA-END; sha256sum "+path,900)
        encoded,checksum=result.split(b'DATA-BEGIN\n',1)[1].split(b'DATA-END\n',1)
        data=base64.b64decode(b''.join(encoded.split()),validate=True)
        digest=hashlib.sha256(data).hexdigest()
        if digest!=checksum.split()[0].decode():raise ValueError('kernel transfer integrity error')
        print(len(data),digest)
        Path(__file__).with_name('h264-zImage').write_bytes(data)
    else:
        print(run(sys.argv[1]).decode(errors='replace'))
