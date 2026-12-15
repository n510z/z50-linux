#include "start.h"
// One blocking poll for both the input FIFO and XDamage, no periodic wakeup.
enum {N=255};
struct record {uint32_t seq; XRectangle rect; uint32_t pad;};
struct ring {uint32_t head;struct record r[N];};
_Static_assert(sizeof(struct record)==16 && sizeof(struct ring)==4084,"damage ABI");
static struct ring *ring;
static int base;
static Damage damage;
static Display *d;
static int ready(void){
    int fd=open("input-ready",O_WRONLY|O_CREAT,0600);
    if(fd<0)return -1;
    close(fd);mark("input");return 0;
}
static int setup(void){
    int err,major,minor;
    if(!XDamageQueryExtension(d,&base,&err)||!XDamageQueryVersion(d,&major,&minor))return -1;
    damage=XDamageCreate(d,DefaultRootWindow(d),XDamageReportDeltaRectangles);
    int fd=open("damage.v4",O_RDWR|O_CREAT|O_TRUNC,0600);
    if(fd<0||ftruncate(fd,sizeof(*ring)))return -1;
    ring=mmap(NULL,sizeof(*ring),PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    close(fd);
    if(ring==MAP_FAILED)return -1;
    return rename("damage.v4","damage");
}
static void events(void){
    int ack=0;
    for(int n=XPending(d);n>0;n--){
        XEvent ev;
        XNextEvent(d,&ev);
        if(ev.type!=base+XDamageNotify)continue;
        XRectangle area=((XDamageNotifyEvent*)&ev)->area;
        uint32_t seq=ring->head+1;
        struct record *r=&ring->r[(seq-1)%N];
        r->rect=area;
        r->seq=seq;
        __atomic_store_n(&ring->head,seq,__ATOMIC_RELEASE);
        ack=1;
    }
    if(ack){XDamageSubtract(d,damage,None,None);XFlush(d);}
}
// Only defer a panel press on a browser page. Walk the topmost child at
// the actual point, not the focused window (keyboard and menus may cover it).
static int window_error(Display *display,XErrorEvent *error){
    // The window under the finger can vanish between the X requests.
    if(error->error_code!=BadWindow&&error->error_code!=BadDrawable)
        fprintf(stderr,"input X error %d request %d\n",error->error_code,error->request_code);
    return 0;
}
static Window page_at(int x,int y){
    Window root=DefaultRootWindow(d),w=root,child;
    int u,v;
    for(int depth=0;depth<4;depth++){
        if(!XTranslateCoordinates(d,root,w,x,y,&u,&v,&child))break;
        if(w!=root){
            char *title=NULL;
            int reader=0,web=0,net=0;
            if(XFetchName(d,w,&title)&&title){
                reader=!strcmp(title,"Z50 Web");
                web=!strcmp(title,"Browser");
                XFree(title);
            }
            XClassHint hint={0};
            if(XGetClassHint(d,w,&hint)){
                net=hint.res_name&&!strcmp(hint.res_name,"netsurf-gtk");
                if(hint.res_name)XFree(hint.res_name);
                if(hint.res_class)XFree(hint.res_class);
            }
            if(reader||web||net){
                XWindowAttributes a;
                if(!XGetWindowAttributes(d,w,&a)||a.map_state!=IsViewable)return None;
                if(reader)return v>=55&&v<295?w:None;
                return v>=(net?44:48)&&v<a.height-20&&u<a.width-18?w:None;
            }
        }
        if(!child)break;
        w=child;
    }
    return None;
}
static Window target;
static int px,py,start_x,start_y,anchor,axis;
static void wheel(int button){
    XTestFakeButtonEvent(d,button,True,0);
    XTestFakeButtonEvent(d,button,False,0);
}
static void finger_move(int x,int y){
    int dx=x-start_x,dy=y-start_y;
    if(!axis){
        if(abs(dx)<12&&abs(dy)<12)return;
        axis=abs(dx)>abs(dy)?1:2;
        anchor=axis==1?start_x:start_y;
        int sign=(axis==1?dx:dy)>0?1:-1;
        anchor-=sign*32;
    }
    int pos=axis==1?x:y;
    int steps=(pos-anchor)/44;
    if(!steps)return;
    anchor+=steps*44;
    if(page_at(start_x,start_y)!=target)return;
    int button=(axis==1?6:4)+(steps<0);
    for(int n=0;n<abs(steps)&&n<6;n++)wheel(button);
}
static int gesture(char *op,int x,int y){
    if(!strcmp(op,"touch")){
        start_x=px;start_y=py;axis=0;
        target=page_at(px,py);
        if(!target)XTestFakeButtonEvent(d,1,True,0);
        return 1;
    }
    if(!strcmp(op,"move")){
        px=x;py=y;
        if(target){finger_move(x,y);return 1;}
    }
    if(target&&!strcmp(op,"button")&&x==1&&!y){
        if(!axis&&page_at(start_x,start_y)==target){
            XTestFakeButtonEvent(d,1,True,0);
            XTestFakeButtonEvent(d,1,False,20);
        }
        target=None;
        XTestFakeMotionEvent(d,-1,px,py,0);
        return 1;
    }
    return 0;
}

static void command(char *s){
    int x,y,delay=15;
    char op[16];
    if(!strcmp(s,"open web 0")||!strcmp(s,"open settings 0")){
        if(fork()==0){
            signal(SIGCHLD,SIG_DFL);
            int fd=open("/dev/null",O_RDONLY);
            if(fd>=0)dup2(fd,0);
            execl("/bin/sh","sh","/opt/z50/launch.sh","--cold",s[5]=='w'?"web":"settings",(char*)0);
            _exit(127);
        }
        return;
    }
    if(sscanf(s,"%15s %d %d %d",op,&x,&y,&delay)<3)return;
    if(gesture(op,x,y))return;
    if(!strcmp(op,"ready")){XSync(d,False);if(ready())exit(2);return;}
    if(!strcmp(op,"move")||!strcmp(op,"click")||!strcmp(op,"tab"))
        XTestFakeMotionEvent(d,-1,x,y,0);
    if(!strcmp(op,"click")){
        XTestFakeButtonEvent(d,1,True,5);
        XTestFakeButtonEvent(d,1,False,delay<0||delay>1000?15:delay);
    }else if(!strcmp(op,"button"))XTestFakeButtonEvent(d,x,y,0);
    else if(!strcmp(op,"key"))XTestFakeKeyEvent(d,x,y,0);
    else if(!strcmp(op,"tab")){
        int code=XKeysymToKeycode(d,XK_Tab);
        XTestFakeKeyEvent(d,code,True,0);
        XTestFakeKeyEvent(d,code,False,0);
    }else if(!strcmp(op,"scroll")){
        int n=y>64||y< -64?64:abs(y);
        while(n--){XTestFakeButtonEvent(d,x,True,0);XTestFakeButtonEvent(d,x,False,0);}
    }
}
int main(int argc,char **argv){
    signal(SIGCHLD,SIG_IGN);
    d=XOpenDisplay(NULL);
    if(!d||chdir("/run/user/1000"))return 2;
    XSetErrorHandler(window_error);
    if(argc==2&&!strcmp(argv[1],"--replay")){
        char line[128];
        while(fgets(line,sizeof(line),stdin)){command(line);XSync(d,False);}
        XCloseDisplay(d);return 0;
    }
    if(setup())return 2;
    struct pollfd p[2]={{0,POLLIN,0},{ConnectionNumber(d),POLLIN,0}};
    char buf[4097];
    size_t rem=0;
    for(;;){
        events();
        if(XPending(d))continue;
        if(poll(p,2,-1)<0){if(errno==EINTR)continue;return 3;}
        if(p[1].revents&(POLLERR|POLLHUP))return 4;
        if(!p[0].revents)continue;
        ssize_t n=read(0,buf+rem,4096-rem);
        if(n<0&&errno==EINTR)continue;
        if(n<=0)return 0;
        rem+=n;buf[rem]=0;
        char *s=buf,*e;
        while((e=strchr(s,'\n'))){
            *e++=0;
            if(strncmp(s,"move ",5)||strncmp(e,"move ",5)||!strchr(e,'\n'))command(s);
            s=e;
        }
        rem-=s-buf;
        if(rem==4096)rem=0;
        memmove(buf,s,rem);
        XFlush(d);
    }
}
