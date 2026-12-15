#include "start.h"
#define KEYBOARD
#include "surface.h"
// Override-redirect keeps focus in the editor, even with JWM focus-on-click.
enum {SYM=256,SHIFT,TOP,BACK,ENTER,LEFT,RIGHT,CLOSE};
static int shift,symbols,top,done;
static struct key {int x,y,w,code;} keys[64];
static int count;
static void key(int x,int row,int w,const char *name,int code,int on){
    int y=row*48;
    keys[count++]=(struct key){x,y,w,code};
    box(x+2,y+2,w-4,44,on?teal:white);
    int chars=0;
    for(const unsigned char *p=(const unsigned char *)name;*p;p++)if((*p&192)!=128)chars++;
    label(x+(w-chars*11)/2,y+31,w-5,on?white:ink,name,1);
}
static void letters(const char *s,int row,int left,int end){
    int n=strlen(s);
    for(int i=0;i<n;i++){
        int x=left+i*(end-left)/n;
        char c=s[i];
        if(shift&&!symbols&&c>='a'&&c<='z')c-=32;
        char title[2]={c,0};
        key(x,row,left+(i+1)*(end-left)/n-x,title,c,0);
    }
}
static void paint(void){
    count=0;
    box(0,0,W,H,line);
    letters("1234567890",0,0,620);
    key(620,0,100,"⌫",BACK,0);
    letters(symbols?"!@#$%^&*()":"qwertyuiop",1,0,720);
    letters(symbols?"-_=+[]{}\\|":"asdfghjkl",2,0,620);
    key(620,2,100,"Ввод",ENTER,1);
    key(0,3,86,symbols?"ABC":"Shift",SHIFT,shift&&!symbols);
    letters(symbols?";:'\"<>?~`":"zxcvbnm",3,86,548);
    key(548,3,57,",",',',0);
    key(605,3,57,".",'.',1);
    key(662,3,58,"/",'/',0);
    key(0,4,88,symbols?"ABC":"#+=",SYM,symbols);
    key(88,4,65,"@",'@',0);
    key(153,4,195,"Пробел",' ',0);
    key(348,4,60,"←",LEFT,0);
    key(408,4,60,"→",RIGHT,0);
    key(468,4,110,top?"Вниз":"Вверх",TOP,0);
    key(578,4,142,"Закрыть",CLOSE,1);
    XSetWindowBackgroundPixmap(d,win,buf);
    XClearWindow(d,win);XFlush(d);
}
static void press(int k){
    KeySym sym;
    switch(k){
    case CLOSE:done=1;return;
    case SHIFT:if(symbols)symbols=0;else shift=!shift;paint();return;
    case SYM:symbols=!symbols;shift=0;paint();return;
    case TOP:top=!top;XMoveWindow(d,win,0,top?0:426-H);XFlush(d);return;
    case BACK:sym=XK_BackSpace;break;
    case ENTER:sym=XK_Return;break;
    case LEFT:sym=XK_Left;break;
    case RIGHT:sym=XK_Right;break;
    default:sym=k;
    }
    KeyCode kc=XKeysymToKeycode(d,sym),mod=XKeysymToKeycode(d,XK_Shift_L);
    if(!kc)return;
    int n=0;KeySym *map=XGetKeyboardMapping(d,kc,1,&n);
    int upper=map&&n>1&&map[1]==sym;
    if(map)XFree(map);
    if(upper)XTestFakeKeyEvent(d,mod,True,0);
    XTestFakeKeyEvent(d,kc,True,0);XTestFakeKeyEvent(d,kc,False,0);
    if(upper)XTestFakeKeyEvent(d,mod,False,0);
    if(shift&&k<256){shift=0;paint();}
    XFlush(d);
}
int main(int argc,char **argv){
    d=XOpenDisplay(NULL);if(!d)return 1;
    Window root=DefaultRootWindow(d);
    Atom sel=XInternAtom(d,"_Z50_KEYBOARD",False);
    XGrabServer(d);
    Window old=XGetSelectionOwner(d,sel);
    if(old!=None){
        if(argc==2&&!strcmp(argv[1],"--toggle"))XSetSelectionOwner(d,sel,None,CurrentTime);
        else XRaiseWindow(d,old);
        XUngrabServer(d);XCloseDisplay(d);return 0;
    }
    XSetWindowAttributes a={.override_redirect=True,.event_mask=ButtonPressMask|ButtonReleaseMask};
    win=XCreateWindow(d,root,0,426-H,W,H,0,CopyFromParent,InputOutput,CopyFromParent,CWOverrideRedirect|CWEventMask,&a);
    XSetSelectionOwner(d,sel,win,CurrentTime);
    XUngrabServer(d);
    XStoreName(d,win,"Z50 Keys");
    buf=XCreatePixmap(d,win,W,H,DefaultDepth(d,0));gc=XCreateGC(d,buf,0,NULL);
    draw=XftDrawCreate(d,buf,DefaultVisual(d,0),DefaultColormap(d,0));
    bold=font=XftFontOpenName(d,0,"DejaVu Sans:style=Bold:pixelsize=19");
    if(!draw||!bold)return 2;
    paint();XMapRaised(d,win);XFlush(d);mark("keys-ready");
    int pending=-1;
    while(!done){
        XEvent e;XNextEvent(d,&e);
        if(e.type==SelectionClear)break;
        if(e.type!=ButtonPress&&e.type!=ButtonRelease)continue;
        int x=e.xbutton.x,y=e.xbutton.y,hit=-1;
        for(int i=0;i<count;i++){
            struct key *k=keys+i;
            if(x>=k->x&&x<k->x+k->w&&y>=k->y&&y<k->y+48)hit=i;
        }
        if(e.type==ButtonPress)pending=hit;
        else {if(hit>=0&&hit==pending)press(keys[hit].code);pending=-1;}
    }
    XCloseDisplay(d);return 0;
}
