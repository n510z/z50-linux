import socket,time
from pathlib import Path
from guest import run
d=Path(__file__).parent
log=d/'drain1-serial.log'
end=time.monotonic()+650
while time.monotonic()<end:
 if log.exists() and b'login:' in log.read_bytes()[-10000:]: break
 time.sleep(2)
else: raise RuntimeError('VM login timeout')
with socket.create_connection(('127.0.0.1',4655),5) as s:
 s.settimeout(5);s.sendall(b'\n');buf=b''; sent=False; end=time.monotonic()+90
 while time.monotonic()<end:
  try:buf+=s.recv(8192)
  except TimeoutError:s.sendall(b'\n')
  if b'login:' in buf and not sent: s.sendall(b'root\n');sent=True
  if b'# ' in buf:break
 else:raise TimeoutError(buf[-300:])
 s.sendall(b'stty -echo; export PS1="# "; echo READY\n');time.sleep(1)
print('VM ready',flush=True)
def cmd(s,t=120):
 result=run(s,t).decode(errors='replace')
 print(result[-1300:],flush=True);return result
cmd('mount --make-rprivate /; mkdir -p /w; modprobe ext4 && mount -t ext4 /dev/vda /w && sha256sum /w/r85-wifi-out/arch/arm/boot/Image')
cmd("grep -q /community /etc/apk/repositories || sed 's@/main@/community@' /etc/apk/repositories | head -1 >> /etc/apk/repositories; apk add --no-progress build-base gcc-arm-none-eabi binutils-arm-none-eabi bc bison flex perl openssl-dev elfutils-dev patch > /tmp/pd-apk.log 2>&1 || { tail -15 /tmp/pd-apk.log; exit 1; }; tail -2 /tmp/pd-apk.log",900)
