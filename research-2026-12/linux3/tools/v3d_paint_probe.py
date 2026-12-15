import time,os,sys
t=float(sys.argv[1])
def mark(label):
 print(label,round(time.clock_gettime(time.CLOCK_BOOTTIME)-t,3),round(time.process_time(),3),flush=True)
mark("python")
import ctypes as c
x=c.CDLL("libX11.so.6")
x.XOpenDisplay.restype=c.c_void_p
d=c.c_void_p(x.XOpenDisplay(None))
assert d.value
root=x.XDefaultRootWindow(d)
p=x.XCreatePixmap(d,root,560,350,x.XDefaultDepth(d,0))
x.XCreateGC.restype=c.c_void_p
gc=c.c_void_p(x.XCreateGC(d,p,0,None))
def paint(rows):
 x.XSetForeground(d,gc,0x182432)
 x.XFillRectangle(d,p,gc,0,0,560,350)
 x.XSetForeground(d,gc,0xffffff)
 for i,s in enumerate(rows[:12]):
  b=s.encode("ascii","replace")[:55]
  x.XDrawString(d,p,gc,16,24+i*26,b,len(b))
 x.XSync(d,0)
paint(["Settings","Display","Keyboard","Pointer","Wi-Fi","Bluetooth","All settings"])
mark("settings_pixmap")
with os.scandir("/media/Card") as it:
 rows=sorted((a.name,a.is_dir()) for a in it)
paint(["Files"]+[("+ " if dr else "  ")+s for s,dr in rows])
mark("files_pixmap")
x.XFreeGC(d,gc)
x.XFreePixmap(d,p)
x.XCloseDisplay(d)
mark("x11_closed")
if len(sys.argv)>2:
 g=c.CDLL("libgtk-3.so.0")
 mark("gtk_loaded")
 assert g.gtk_init_check(None,None)
 mark("gtk_init")
 g.gtk_window_new.restype=c.c_void_p
 w=c.c_void_p(g.gtk_window_new(0))
 g.gtk_widget_realize(w)
 mark("gtk_realize")
 g.gtk_widget_destroy(w)

