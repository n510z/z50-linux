# Synthetic input device in the disposable ARM guest only.
import struct,fcntl,os,time
f=os.open('/dev/uinput',os.O_WRONLY|os.O_NONBLOCK)
for n in (1,3):fcntl.ioctl(f,0x40045564,n)
for n in range(304,319):fcntl.ioctl(f,0x40045565,n)
for n in [16,17]:fcntl.ioctl(f,0x40045567,n)
a=[0]*256
a[16]=a[17]=1
a[64+16]=a[64+17]=-1
os.write(f,struct.pack('=80sHHHHI256i',b'8BitDo Pro 2 (test)',5,0x2dc8,0x6006,1,0,*a))
fcntl.ioctl(f,0x5501)
def push(code,val,kind=1):
 os.write(f,struct.pack('=IIHHi',0,0,kind,code,val)+bytes(16))
for _ in range(100):
 if os.path.exists('/tmp/go'):break
 time.sleep(.25)
time.sleep(4)
print('PAD-DEVICE',os.stat('/dev/z50pad').st_mode,flush=True)
push(16,1,3);time.sleep(.15);push(16,0,3);time.sleep(.3)
push(16,-1,3);time.sleep(.15);push(16,0,3);time.sleep(.3)
push(304,1);time.sleep(.18);push(304,0)
for _ in range(320):
 if os.path.exists('/tmp/exitgame'):break
 time.sleep(.25)
time.sleep(1)
push(314,1);push(315,1);time.sleep(1.2)
push(314,0);push(315,0)
print('SYNTHETIC-EXIT',flush=True)
time.sleep(4)
