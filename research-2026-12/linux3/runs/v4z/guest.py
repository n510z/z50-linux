import base64, gzip, hashlib, os, socket, sys, time, uuid
from pathlib import Path
def run(cmd, timeout=60):
    tag=uuid.uuid4().hex[:12].encode()
    buf=bytearray()
    with socket.create_connection(('127.0.0.1',4755),5) as s:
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

if __name__=='__main__':print(run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 60).decode(errors='replace'))
