"""Test input-v page gestures under the actual X server, without websites."""
import ctypes as c, subprocess, time, sys
x=c.CDLL("libX11.so.6")
d=x.XOpenDisplay(None)
assert d and c.sizeof(c.c_void_p)==4
root=x.XDefaultRootWindow(d)
w=x.XCreateSimpleWindow(d,root,0,0,380,300,0,0,0xffffff)
x.XStoreName(d,w,b"Z50 Web")
x.XSelectInput(d,w,4|8)
x.XMapRaised(d,w)
x.XSync(d,0)
time.sleep(.6)
def replay(x0,y0,dx,dy,expect):
 u,v,z=c.c_int(),c.c_int(),c.c_ulong()
 assert x.XTranslateCoordinates(d,w,root,x0,y0,c.byref(u),c.byref(v),c.byref(z))
 a,b=u.value,v.value
 cmd=f"move {a} {b}\ntouch 1 1\nmove {a+dx} {b+dy}\nbutton 1 0\n"
 if '--fifo' in sys.argv:
  with open('/run/user/1000/pointer','w') as fifo:
   fifo.write(cmd)
 else:
  subprocess.run(['/opt/z50/input-v','--replay'],input=cmd.encode(),check=True)
 time.sleep(.55)
 x.XSync(d,0)
 e=(c.c_ulong*24)()
 got=[]
 while x.XPending(d):
  x.XNextEvent(d,c.byref(e))
  if e[0] in (4,5):got.append(e[13]*(1 if e[0]==4 else -1))
 print(dx,dy,got,flush=True)
 assert got==expect,(expect,got)
replay(80,140,3,5,[1,-1])
replay(80,145,1,-100,[5,-5]*3)
replay(80,145,1,60,[4,-4]*2)
replay(180,140,-64,10,[7,-7]*2)
replay(180,140,64,10,[6,-6]*2)
replay(80,20,1,50,[1,-1])
x.XDestroyWindow(d,w)
x.XCloseDisplay(d)
print('GESTURE-PASS')
