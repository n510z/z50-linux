import ctypes as c,os,time,fcntl,struct
f=os.open('/dev/z50pad',os.O_RDONLY|os.O_NONBLOCK)
io=lambda n,k:fcntl.ioctl(f,n,bytes(k))
x=c.CDLL('libX11.so.6')
x.XOpenDisplay.restype=c.c_void_p
d=c.c_void_p(x.XOpenDisplay(None))
window=c.c_ulong()
rev=c.c_int()
q=c.create_string_buffer(32)
names={52:'B',38:'Y',23:'Select',36:'Start',111:'Up',116:'Down',113:'Left',114:'Right',53:'A',39:'X',24:'L',25:'R',95:'MENU'}
def focus():
 x.XGetInputFocus(d,c.byref(window),c.byref(rev))
 return window.value
sn=focus()
axes=[0,1,2,5,9,10,16,17]
def get(a):return struct.unpack('<6i',io(0x80184540+a,24))[:3]
print('START',time.monotonic(),sn,[(a,get(a)) for a in axes],flush=True)
start=time.monotonic()
prev=None
while time.monotonic()-start<140 and not os.path.exists('/run/user/1000/end28'):
 if focus()!=sn:break
 keys=int.from_bytes(io(0x80604518,96),'little')
 data=[i for i in range(288,320) if (keys>>i)&1]
 for a in axes:
  v,lo,hi=get(a)
  if a in (9,10):
   if v>lo+(hi-lo)//3:data.append('Z'+str(a))
  elif hi>lo and abs(2*v-hi-lo)>(hi-lo)*.55:data.append(str(a)+('+' if 2*v>hi+lo else '-'))
 x.XQueryKeymap(d,q)
 pressed=[name for k,name in names.items() if q.raw[k//8]&(1<<(k%8))]
 pair=(data,pressed)
 if pair!=prev:print(round(time.monotonic()-start,2),data,pressed,flush=True)
 prev=pair
 time.sleep(.043)
print('END',flush=True)
