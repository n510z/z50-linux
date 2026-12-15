import fcntl, os, struct, time, stat

# Physical positions follow the 8BitDo labels. D mode exposes 15 keys.
DKEY={304:'a',305:'b',307:'x',308:'y',310:'l',311:'r',314:'select',315:'start',
      544:'up',545:'down',546:'left',547:'right'}
XKEY=dict(DKEY)
XKEY.update({304:'b',305:'a',307:'y',308:'x'})

class Pad:
    def __init__(self):
        self.fd=None
        self.down=set()
        self.axes={}
        self.bounds={}
        self.mode='D'
        self.profile='Auto'
    def connect(self):
        if self.fd is not None:
            return
        fd=os.open('/dev/z50pad',os.O_NONBLOCK|os.O_RDONLY|os.O_CLOEXEC)
        try:
            if not stat.S_ISCHR(os.fstat(fd).st_mode):
                raise OSError('no event device')
            caps=fcntl.ioctl(fd,0x80604521,bytes(96))
            codes=[i for i in range(288,319) if caps[i//8] & (1<<(i%8))]
            if len(codes)<6:
                raise OSError('missing pad buttons')
            self.mode='D' if 306 in codes or 309 in codes else 'X'
            self.assign=dict(DKEY if self.mode=='D' else XKEY)
            if codes[0]==288:
                self.assign.update({288+i:k for i,k in enumerate(('a','b','','x','y','','l','r','','','select','start')) if k})
                self.mode='D'
            self.bounds={}
            for axis in [0,1]:
                try:
                    cur,lo,hi,*_=struct.unpack('=6i',fcntl.ioctl(fd,0x80184540+axis,bytes(24)))
                    if hi>lo:self.bounds[axis]=(lo,hi)
                except OSError:pass
            fcntl.ioctl(fd,0x40044590,1)
            self.fd=fd
        except Exception:
            os.close(fd)
            raise
    def close(self):
        if self.fd is not None:
            os.close(self.fd)
        self.fd=None
        self.down.clear()
        self.axes.clear()
    def event(self,kind,code,v):
        if kind==1 and v!=2:
            if v:self.down.add(code)
            else:self.down.discard(code)
        elif kind==3 and code in (0,1,16,17):
            if code in (0,1):
                if code not in self.bounds:return
                lo,hi=self.bounds[code]
                d=2*v-hi-lo
                v=0 if abs(d)*5 < 2*(hi-lo) else (1 if d>0 else -1)
            self.axes[code]=v
        elif kind==0 and code==3:
            self.down.clear()
            self.axes.clear()
    def state(self):
        lut=self.assign if self.profile=='Auto' else (DKEY if self.profile=='D' else XKEY)
        buttons={lut[i] for i in self.down if i in lut}
        for axis,pair in [(16,('left','right')),(17,('up','down'))]:
            v=self.axes.get(axis,0) or self.axes.get(axis-16,0)
            if v:buttons.add(pair[int(v>0)])
        return buttons
    def poll(self):
        try:
            # Native software is 32-bit ARM, Linux input_event is 16 bytes.
            raw=os.read(self.fd,16*96)
            if not raw:raise OSError('disconnected')
            for _,_,typ,code,v in struct.iter_unpack('=IIHHi',raw):
                self.event(typ,code,v)
        except BlockingIOError:pass
        except OSError:self.close()
        return self.state() if self.fd is not None else set()
