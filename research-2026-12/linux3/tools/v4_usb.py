"""Strict stop-and-wait COM transport for the Z50 Linux shell."""
import serial,hashlib,time,base64,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
class Board:
    def __enter__(self):
        self.s=serial.Serial('COM3',115200,timeout=.2,write_timeout=5)
        self.s.reset_input_buffer()
        self.cmd('',5)
        if 'Linux' not in self.cmd('sh uname -s'):raise RuntimeError('unexpected shell')
        return self
    def __exit__(self,*a):self.s.close()
    def cmd(self,line,timeout=25):
        self.s.write((line+'\n').encode())
        t=time.monotonic()+timeout
        data=b''
        while time.monotonic()<t:
            data+=self.s.read(self.s.in_waiting or 1)
            if data.endswith(b'z50> '):
                return data[:-5].decode('utf8','replace').replace('\r','').strip()
        raise RuntimeError((line[:30],data[-200:]))
    def check(self,line,want,timeout=25):
        out=self.cmd(line,timeout)
        if want not in out:raise ValueError((line[:32],out[-300:]))
        return out
    def send(self,path,dest):
        b=path.read_bytes()
        h=hashlib.sha256(b).hexdigest()
        self.check(f'upload begin {dest} {len(b)}',f'ready {len(b)}')
        start=time.monotonic()
        for n,i in enumerate(range(0,len(b),2688)):
            chunk=base64.b64encode(b[i:i+2688]).decode()
            self.check(f'upload data {n} {chunk}',f'ok {n+1}')
            if n and n%500==0:print(dest,i,len(b),round(i/(time.monotonic()-start)/1024),'KiB/s',flush=True)
        print(self.check(f'upload end {h}','sha256 '+h,60),flush=True)
if __name__=='__main__':
    with Board() as board:
        board.send(root/'runs/v4/quick','/run/quick-v4')
        print(board.check('sh chmod 755 /run/quick-v4 && cp /run/quick-v4 /run/z50-x/root/opt/z50/quick-v4 && echo COPIED','COPIED'))
        for name in ('settings','files','settings','files'):
            out=board.cmd(f'user read t rest < /proc/uptime; echo start=$t; /opt/z50/quick-v4 {name} --probe; echo status=$?')
            print(out,flush=True)
            if 'status=0' not in out or 'ready' not in out:raise RuntimeError(name)
        print(board.cmd('sh ps | grep -v grep | grep quick-v4 || echo no-quick-process'))
