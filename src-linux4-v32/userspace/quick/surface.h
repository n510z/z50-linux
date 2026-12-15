// Xft public ABI. Font objects are opaque, no direct dependency on FreeType.
typedef struct {unsigned long pixel; XRenderColor color;} Ink;
extern void *XftDrawCreate(Display*,Drawable,Visual*,Colormap);
extern void *XftFontOpenName(Display*,int,const char*);
extern void XftDrawStringUtf8(void*,const Ink*,void*,int,int,const unsigned char*,int);
extern Bool XftDrawSetClipRectangles(void*,int,int,const XRectangle*,int);
#ifdef KEYBOARD
enum {W=720,H=240};
#elif defined(CINEMA)
enum {W=720,H=480};
#else
enum {W=650,H=366};
#endif
enum {ROWS=6,white=0xffffff,ink=0x17334a,muted=0x536c7a,
      teal=0x00695f,pale=0xe0f4ef,bg=0xf1f5f8,line=0xd8e3e8};
static Display *d;
static Window win;
static Pixmap buf;
static GC gc;
static void *draw,*font,*bold;
static void box(int x,int y,int w,int h,int c){
    XSetForeground(d,gc,c);
    XFillRectangle(d,buf,gc,x,y,w,h);
}
static void label(int x,int y,int width,int c,const char *s,int strong){
    XRectangle rect={x,y-23,width,30};
    Ink color={c,{(c>>16)*257,((c>>8)&255)*257,(c&255)*257,65535}};
    XftDrawSetClipRectangles(draw,0,0,&rect,1);
    XftDrawStringUtf8(draw,&color,strong?bold:font,x,y,(const unsigned char*)s,strlen(s));
}
#ifndef KEYBOARD
static void button(int x,int y,int w,const char *s,int active){
    box(x,y,w,40,active?teal:white);
    label(x+11,y+27,w-17,active?white:ink,s,1);
}

static Atom closemsg;
static void init_window(const char *title){
    d=XOpenDisplay(NULL);if(!d)exit(2);
    Window root=DefaultRootWindow(d);
    win=XCreateSimpleWindow(d,root,30,43,W,H,0,ink,bg);
    XStoreName(d,win,title);
    XSizeHints h={.flags=PMinSize|PMaxSize,.min_width=W,.max_width=W,.min_height=H,.max_height=H};
    XSetWMNormalHints(d,win,&h);
    closemsg=XInternAtom(d,"WM_DELETE_WINDOW",False);
    XSetWMProtocols(d,win,&closemsg,1);
    XSelectInput(d,win,ExposureMask|ButtonPressMask|KeyPressMask);
    buf=XCreatePixmap(d,win,W,H,DefaultDepth(d,0));
    gc=XCreateGC(d,buf,0,NULL);
    draw=XftDrawCreate(d,buf,DefaultVisual(d,0),DefaultColormap(d,0));
    font=XftFontOpenName(d,0,"DejaVu Sans:pixelsize=18");
    bold=XftFontOpenName(d,0,"DejaVu Sans:style=Bold:pixelsize=18");
    if(!draw||!font||!bold)exit(3);

    XSetGraphicsExposures(d,gc,False);
#ifdef CINEMA
    Atom full=XInternAtom(d,"_NET_WM_STATE_FULLSCREEN",False);
    XChangeProperty(d,win,XInternAtom(d,"_NET_WM_STATE",False),XA_ATOM,32,PropModeReplace,(unsigned char*)&full,1);
    XSelectInput(d,win,ExposureMask|ButtonPressMask|KeyPressMask|StructureNotifyMask);
#endif
    XMapRaised(d,win);
    XFlush(d);
}

#endif
