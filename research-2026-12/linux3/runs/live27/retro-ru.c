/* Native X11 launcher and Bluetooth input bridge. C headers from v4/headers.c */
#include "start.h"
extern int ioctl(int,unsigned long,...);
typedef struct {unsigned long pixel; XRenderColor color;} Ink;
extern void *XftDrawCreate(Display*,Drawable,Visual*,Colormap);
extern void *XftFontOpenName(Display*,int,const char*);
extern void XftDrawStringUtf8(void*,const Ink*,void*,int,int,const unsigned char*,int);
extern Bool XftDrawSetClipRectangles(void*,int,int,const XRectangle*,int);
#define RT "/run/user/1000/"
#define ACTIVE RT "retro-active"
enum {W=632,H=366,ROWS=5,FORE=0x16334a,TEAL=0x00695f,BG=0xf1f5f8,WHITE=0xffffff};
static Display *d;
static Window win;
static Pixmap buf;
static GC gc;
static void *draw,*font,*bold;
static Atom pidAtom;
static const char *dirs[]={"NES","SEGA","SNES"};
static const char *titles[]={"Dendy   /   NES","Sega Mega Drive","Super Nintendo"};
static const char *ext[]={".nes",".md   .gen   .bin",".sfc   .smc"};
static char **files;
static int n,idx,sys,done,dirty=1,profile,xmode,fd=-1,axis[4],lo[2],hi[2],generic;
static unsigned sent,held,buttons;
static pid_t game,bt;
static Window surface,bar,minimized;
static int visible,full,classic;
static void releasepad(void);
static long long retry,escapeAt;
static const char *msg;
static long long ms(void){
    struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000LL+t.tv_nsec/1000000;
}
static void rect(int x,int y,int w,int h,int c){
    XSetForeground(d,gc,c); XFillRectangle(d,buf,gc,x,y,w,h);
}
static void label(int x,int y,int w,int c,const char *s,int strong){
    XRectangle r={x,y-22,w,29};
    Ink color={c,{(c>>16)*257,((c>>8)&255)*257,(c&255)*257,65535}};
    XftDrawSetClipRectangles(draw,0,0,&r,1);
    XftDrawStringUtf8(draw,&color,strong?bold:font,x,y,(const unsigned char*)s,strlen(s));
}

// The indices in this table are independent of the SDL scancodes.
// Columns match OK, AE-L, half-shutter, i, REC, Fn1, Fn2, Playback.
static const char *physical[]={"OK","AE-L/AF-L","Спуск ½","i","REC","Fn1","Fn2","Просмотр ▶"};
static const char *action[][9]={
 {"—","A","B","Select","Start"},
 {"—","A","B","C","Mode","Start","X","Y","Z"},
 {"—","A","B","X","Select","Start","Y","L","R"}
};
static const unsigned char codes[][9]={
 {0,53,52,23,36},{0,38,52,53,23,36,24,39,25},{0,53,52,39,23,36,38,24,25}
};
static const unsigned char defaults[][8]={
 {1,2,2,3,4,1,2,4},{1,2,3,4,5,6,7,5},{1,2,3,4,5,6,8,5}
};
static int editing,lease=-1,mode;
static unsigned char mapping[9],learnFirst;
static long long learnUntil;
static uint32_t learnSeq;
extern int flock(int,int);
static void modeFile(int value){
    if(value==mode && (value||lease<0))return;
    if(!value){
        if(lease>=0){unlink(RT "retro-mode");close(lease);lease=-1;}
        mode=0;return;
    }
    if(lease<0){
        unlink(RT "retro-mode");
        lease=open(RT "retro-mode",O_CREAT|O_EXCL|O_RDWR|O_CLOEXEC|O_NOFOLLOW,0600);
        if(lease<0)return;
        if(flock(lease,2|4)<0){close(lease);lease=-1;return;}
    }
    unsigned char b[10]={value};
    for(int i=0;i<8;i++)b[i+1]=codes[sys][mapping[i]];
    b[9]=mapping[8];
    if(pwrite(lease,b,sizeof b,0)==sizeof b)mode=value;
    else modeFile(0);
}
static void resetKeys(void){memcpy(mapping,defaults[sys],8);mapping[8]=0;}
static int keyPath(char *p,size_t n){
    const char *home=getenv("HOME");
    return home && home[0]=='/' && snprintf(p,n,"%s/.z50-buttons-%s",home,dirs[sys])<(int)n;
}
static void readKeys(void){
    char p[256];resetKeys();
    if(!keyPath(p,sizeof p))return;
    int f=open(p,O_RDONLY|O_NONBLOCK|O_NOFOLLOW|O_CLOEXEC);
    if(f<0)return;
    unsigned char b[10];
    int ok=read(f,b,sizeof b)==sizeof mapping;close(f);
    if(!ok || b[8]>0x5e)return;
    for(int i=0;i<8;i++)if(b[i]>=(sys?9:5))return;
    memcpy(mapping,b,sizeof mapping);
}
static int saveKeys(void){
    char p[256],tmp[280];
    if(!keyPath(p,sizeof p))return 0;
    snprintf(tmp,sizeof tmp,"%s.XXXXXX",p);
    int f=mkstemp(tmp);
    if(f<0)return 0;
    int ok=write(f,mapping,sizeof mapping)==sizeof mapping&&fsync(f)==0;
    if(close(f)||!ok||rename(tmp,p)){unlink(tmp);return 0;}
    return 1;
}
static int learnSample(void){
    int f=open("/run/z50-control/retro-key",O_RDONLY|O_CLOEXEC);
    if(f<0)return 0;
    unsigned char b[5];int n=read(f,b,5);close(f);
    if(n!=5||!memcmp(&learnSeq,b,4))return 0;
    memcpy(&learnSeq,b,4);return b[4];
}
static void endLearn(const char *text){
    learnUntil=0;modeFile(0);msg=text;dirty=1;
}
static void checkLearn(void){
    if(!learnUntil)return;
    if(ms()>=learnUntil){endLearn("Нет сигнала ▶. Используйте REC или Start на панели");return;}
    int k=learnSample();
    if(!k)return;
    if(!learnFirst){learnFirst=k;msg="Ещё раз нажмите и отпустите ▶";dirty=1;return;}
    if(k!=learnFirst){endLearn("Нажатия различаются. Повторите настройку");return;}
    mapping[8]=k;
    endLearn("Сигнал ▶ найден. Нажмите «Сохранить»");
}
static void keyClick(int x,int y){
    if(learnUntil){endLearn(NULL);return;}
    dirty=1;msg=NULL;
    if(y>=53&&y<277&&x>=8&&x<624){
        int i=2*((y-53)/56)+(x>=316);
        mapping[i]=(mapping[i]+1)%(sys?9:5);return;
    }
    if(y<282||y>=332)return;
    if(x<160){
        learnFirst=0;learnSample();modeFile(3);
        if(mode!=3){msg="Нет связи с вводом";return;}
        learnUntil=ms()+15000;msg="Нажмите ▶ дважды. Касание отменяет обучение";
    }else if(x<299)resetKeys();
    else if(x<451){readKeys();editing=0;}
    else if(saveKeys()){editing=0;msg="Кнопки сохранены";}
    else msg="Не удалось сохранить раскладку";
}
static void keyView(void){
    label(14,33,604,FORE,"Кнопки камеры    ·    нажмите для смены действия",1);
    for(int i=0;i<8;i++){
        int x=8+310*(i%2),y=53+56*(i/2);
        rect(x,y,306,52,WHITE);
        label(x+12,y+33,158,FORE,physical[i],0);
        label(x+174,y+33,126,TEAL,action[sys][mapping[i]],1);
    }
    rect(8,282,148,50,TEAL);rect(162,282,132,50,WHITE);
    rect(300,282,146,50,WHITE);rect(452,282,172,50,TEAL);
    label(18,314,136,WHITE,mapping[8]?"▶ Заново":"▶ Обучить",1);
    label(196,314,92,FORE,"Сброс",1);label(334,314,96,FORE,"Назад",1);
    label(480,314,142,WHITE,"Сохранить",1);
    label(12,357,610,FORE,msg?msg:titles[sys],0);
}
static void redraw(void){
    char line[180];
    rect(0,0,W,H,BG);
    if(editing){keyView();goto present;}
    for(int i=0;i<3;i++){
        rect(8+i*207,7,201,44,i==sys?TEAL:WHITE);
        label(19+i*207,35,183,i==sys?WHITE:FORE,titles[i],1);
    }
    snprintf(line,sizeof line,"ROMS/%s   ·   %s     %d / %d",dirs[sys],ext[sys],n?idx+1:0,n);
    if(sys==2){
        rect(8,52,240,45,TEAL);
        label(18,81,224,WHITE,classic?"Ядро  ·  Mednafen":"Ядро  ·  Snes9x",1);
    }else label(12,77,241,FORE,line,0);
    rect(255,52,134,45,TEAL);label(280,81,102,WHITE,"Кнопки",1);
    rect(395,52,229,45,bt?0x87450e:TEAL);
    label(408,81,210,WHITE,bt?"Bluetooth  ·  открыт":fd<0?"Bluetooth     ›":(xmode?"Bluetooth  ·  X   ›":"Bluetooth  ·  D   ›"),1);
    for(int j=0;j<ROWS;j++){
        int k=idx/ROWS*ROWS+j;
        rect(8,98+j*39,W-16,38,k==idx&&n?0xd4efe9:WHITE);
        if(k<n)label(22,124+j*39,W-42,FORE,files[k],k==idx);
    }
    if(!n){
        label(45,164,546,FORE,"Пока нет игр. Добавьте свои файлы на карту",1);
        snprintf(line,sizeof line,"ROMS/%s     %s",dirs[sys],ext[sys]);
        label(45,204,545,TEAL,line,1);
    }
    rect(8,298,151,43,WHITE);rect(165,298,66,43,WHITE);
    rect(237,298,158,43,n?TEAL:0x688482);rect(401,298,66,43,WHITE);rect(473,298,151,43,WHITE);
    label(18,326,138,FORE,profile==0?"Пад   ·   Авто":(profile==1?"Пад   ·   D":"Пад   ·   X"),1);
    label(187,326,38,FORE,"↑",1);label(421,326,38,FORE,"↓",1);
    label(257,326,134,WHITE,minimized?"Продолжить":"Играть",1);label(491,326,124,FORE,"Закрыть",1);
    label(12,361,608,msg?0x9b451c:FORE,msg?msg:"A / OK — нажать     ·     Select + Start — выход из игры",0);
present:
    XCopyArea(d,buf,win,gc,0,0,W,H,0,0);XFlush(d);dirty=0;
}
static int cmp(const void *a,const void *b){return strcasecmp(*(char*const*)a,*(char*const*)b);}
static void scan(int s){
    for(int i=0;i<n;i++)free(files[i]);
    n=idx=0;sys=(s+3)%3;readKeys();dirty=1;msg=NULL;
    char path[90];snprintf(path,sizeof path,"/media/Card/ROMS/%s",dirs[sys]);
    DIR *dir=opendir(path);
    if(!dir)return;
    struct dirent *de;
    while((de=readdir(dir))&&n<16384){
        char *e=strrchr(de->d_name,'.');
        if(!e||de->d_name[0]=='.'||de->d_type==DT_DIR)continue;
        if(sys==0?strcasecmp(e,".nes"):sys==1?(strcasecmp(e,".md")&&strcasecmp(e,".gen")&&strcasecmp(e,".bin")):(strcasecmp(e,".sfc")&&strcasecmp(e,".smc")))continue;
        if(!(n%128)){char **p=realloc(files,(n+128)*sizeof *p);if(!p)break;files=p;}
        if(!(files[n]=strdup(de->d_name)))break;
        n++;
    }
    closedir(dir);
    if(n>1)qsort(files,n,sizeof *files,cmp);
}
static void moveby(int step){if(n)idx=(idx+step+n)%n;dirty=1;msg=NULL;}
static void play(void){
    if(game){
        if(minimized){
            XMapRaised(d,minimized);XFlush(d);
            mark("retro.resume");
        }
        return;
    }
    if(!n)return;
    char path[1200];snprintf(path,sizeof path,"/media/Card/ROMS/%s/%s",dirs[sys],files[idx]);
    msg="Открываю игру…";redraw();
    pid_t child=fork();
    if(child<0){msg="Не удалось запустить игру";dirty=1;return;}
    if(!child){
        int f=open(RT "retro.log",O_CREAT|O_TRUNC|O_WRONLY,0600);
        if(f>=0){dup2(f,1);dup2(f,2);close(f);}
        execl("/bin/sh","sh","/opt/z50/play.sh",dirs[sys],path,classic?"classic":"fast",(char*)NULL);
        _exit(126);
    }
    game=child;mark("retro.start");
}
static void sendkeys(unsigned wanted){
    /* SDL2 scancodes are set explicitly by play.sh. These are X11 evdev codes. */
    static const int key[]={53,52,39,38,24,25,23,36,113,114,111,116,9};
    if(sent==wanted)return;
    for(int i=0;i<13;i++)if((sent^wanted)&(1u<<i))
        XTestFakeKeyEvent(d,key[i],(wanted>>i)&1,0);
    XFlush(d);sent=wanted;
}
static Window focused(void){
    Window w;int revert;
    XGetInputFocus(d,&w,&revert);
    if(!game)return w==win;
    if(w<=1)return 0;
    Atom type;int format;unsigned long len,after;unsigned char *data=NULL;
    int ok=XGetWindowProperty(d,w,pidAtom,0,1,False,6,&type,&format,&len,&after,&data)==Success
        && data&&len==1&&format==32&&*(unsigned long*)data==(unsigned long)game;
    if(data)XFree(data);
    return ok?w:0;
}

// Only grab a tap and F11 inside our own SDL child. Leave the desktop alone.
static Pixmap barbuf;
static void *bardraw;
static long long nextFocus,hideAt;
static void paintbar(void){
    void *save=draw;Pixmap pix=buf;
    draw=bardraw;buf=barbuf;
    rect(0,0,W,60,FORE);
    rect(4,4,84,52,TEAL);rect(92,4,78,52,WHITE);rect(174,4,86,52,WHITE);
    rect(264,4,128,52,WHITE);rect(396,4,114,52,WHITE);rect(514,4,114,52,0xa04142);
    label(12,37,76,WHITE,"Скрыть",1);label(105,37,65,FORE,"Start",1);
    label(186,37,74,FORE,"Select",1);label(271,37,121,FORE,full?"В окно":"Весь экран",1);
    label(405,37,105,FORE,"Свернуть",1);label(525,37,101,WHITE,"Закрыть",1);
    XCopyArea(d,barbuf,bar,gc,0,0,W,60,0,0);
    draw=save;buf=pix;XFlush(d);
}
static void syncMode(void){
    modeFile(!surface?0:(full && sys==2?4:1)+visible);
}
static uint32_t tapSeq;
static unsigned tapSample(void){
    int f=open("/run/z50-control/retro-tap",O_RDONLY|O_CLOEXEC);
    if(f<0)return 0;
    uint32_t packet[2];
    int n=read(f,packet,8);close(f);
    if(n!=8||packet[0]==tapSeq)return 0;
    tapSeq=packet[0];return packet[1]+1;
}
static void toggle(int show){
    visible=show;
    if(show){sendkeys(0);releasepad();XMapRaised(d,bar);paintbar();hideAt=0;mark("retro.panel");}
    else XUnmapWindow(d,bar);
    syncMode();XFlush(d);
}
static void track(Window w){
    if(w==surface){if(w)syncMode();return;}
    if(surface){
        XUngrabButton(d,1,AnyModifier,surface);
        XUngrabKey(d,95,AnyModifier,surface);
    }
    releasepad();full=0;surface=w;
    if(w){minimized=0;msg=NULL;(void)tapSample();}
    toggle(0);
    if(!w)return;
    XGrabButton(d,1,AnyModifier,w,False,ButtonPressMask,GrabModeAsync,GrabModeAsync,None,None);
    XGrabKey(d,95,AnyModifier,w,False,GrabModeAsync,GrabModeAsync);
    XSelectInput(d,w,StructureNotifyMask|FocusChangeMask);
    XWindowAttributes attr;
    if(XGetWindowAttributes(d,w,&attr))full=attr.width>=720&&attr.height>=480;
    syncMode();mark("retro.focus");
    XFlush(d);
}
static void barAction(int x){
    if(x>=394 && x<512){
        Window w=surface;
        if(XIconifyWindow(d,w,DefaultScreen(d))){
            minimized=w;track(0);
            XMapRaised(d,win);dirty=1;msg="Игра свёрнута. Нажмите «Продолжить».";
            mark("retro.minimize");
        }
        XFlush(d);return;
    }
    toggle(0);
    if(x<90)return;
    int key=x>=512?9:x<172?36:x<262?23:36;
    int alt=x>=262 && x<394;
    if(alt)XTestFakeKeyEvent(d,64,True,0);
    XTestFakeKeyEvent(d,key,True,0);XTestFakeKeyEvent(d,key,False,100);
    if(alt)XTestFakeKeyEvent(d,64,False,0);
    XFlush(d);
}
static void panelTap(void){
    unsigned tap=tapSample();
    if(!tap || !surface || focused()!=surface)return;
    --tap;
    int x=tap&65535,y=tap>>16;
    if(visible && y>=8 && y<68 && x>=44 && x<44+W)barAction(x-44);
    else toggle(!visible);
}
static void gameEvent(XEvent *e){
    if(e->type==ConfigureNotify&&e->xconfigure.window==surface){
        full=e->xconfigure.width>=720&&e->xconfigure.height>=480;
        syncMode();
        if(visible){XRaiseWindow(d,bar);paintbar();}
    }
    if(e->type==DestroyNotify&&e->xdestroywindow.window==surface)track(0);
    if(e->type==FocusOut&&e->xfocus.mode==NotifyNormal&&e->xfocus.window==surface){
        sendkeys(0);track(0);
    }
    if(e->type==Expose&&e->xexpose.window==bar&&visible)paintbar();
    if(e->type==KeyPress&&e->xkey.window==surface&&e->xkey.keycode==95){
        toggle(!visible);
        if(visible)hideAt=0; // MENU keeps the cursor until dismissed.
    }
    if(e->type!=ButtonPress||e->xbutton.button!=1)return;
    if(e->xbutton.window==surface){toggle(!visible);return;}
    if(!visible||e->xbutton.window!=bar||focused()!=surface)return;
    barAction(e->xbutton.x);
}
static void releasepad(void){
    if(fd>=0)close(fd);
    fd=-1;held=buttons=0;memset(axis,0,sizeof axis);
    sendkeys(0);dirty=1;escapeAt=0;
}
static void connectpad(void){
    retry=ms()+900;
    int f=open("/dev/z50pad",O_RDONLY|O_NONBLOCK|O_CLOEXEC);
    if(f<0)return;
    unsigned char caps[96]={0};
    if(ioctl(f,0x80604521UL,caps)<0||(!(caps[38]&1)&&!(caps[36]&1))||ioctl(f,0x40044590UL,1)<0){close(f);return;}
    generic=(caps[36]&1)&&!(caps[38]&1);
    xmode=profile?profile==2:!(generic||(caps[38]&0x24));
    for(int i=0;i<2;i++){
        int a[6]={0};ioctl(f,0x80184540UL+i,a);lo[i]=a[1];hi[i]=a[2];
    }
    fd=f;dirty=1;mark("retro.pad");
}
static void input(int kind,int code,int val){
    if(kind==1&&val!=2){
        if(generic&&code>=288&&code<=302)code+=16;
        int bit=-1;
        switch(code){
        case 304:bit=xmode?1:0;break;case 305:bit=xmode?0:1;break;
        case 307:bit=xmode?3:2;break;case 308:bit=xmode?2:3;break;
        case 310:bit=4;break;case 311:bit=5;break;
        case 314:bit=6;break;case 315:bit=7;break;
        case 546:bit=8;break;case 547:bit=9;break;case 544:bit=10;break;case 545:bit=11;break;
        }
        if(bit>=0){if(val)buttons|=1u<<bit;else buttons&=~(1u<<bit);}
    }else if(kind==3){
        if(code==16||code==17)axis[code-14]=val;
        if(code<=1&&hi[code]>lo[code]){
            long long v=2LL*val-lo[code]-hi[code],r=(long long)hi[code]-lo[code];
            axis[code]=(5*v>2*r)-(5*v< -2*r);
        }
    }else if(kind==0&&code==3){buttons=0;memset(axis,0,sizeof axis);}
}
static void update(void){
    int x=axis[2]?axis[2]:axis[0],y=axis[3]?axis[3]:axis[1];
    unsigned state=buttons|((x<0)<<8)|((x>0)<<9)|((y<0)<<10)|((y>0)<<11);
    unsigned press=state&~held;held=state;
    if((state&192)!=192)escapeAt=0;
    if(!state){sendkeys(0);return;}
    if(!focused()||editing){sendkeys(0);return;}
    if(game){
        if((state&192)==192){
            if(!escapeAt)escapeAt=ms()+600;
            sendkeys(ms()>=escapeAt?4096:0);
        }else sendkeys(state);
    }else if(press&256)scan(sys-1);
    else if(press&512)scan(sys+1);
    else if(press&1024)moveby(-1);
    else if(press&2048)moveby(1);
    else if(press&129)play();
    else if(press&2)done=1;
}
static int xerr(Display *display,XErrorEvent *e){return 0;}
int main(int argc,char **argv){
    d=XOpenDisplay(NULL);if(!d)return 2;
    XSetErrorHandler(xerr);
    Atom owner=XInternAtom(d,"_Z50_RETRO",False),wm=XInternAtom(d,"WM_DELETE_WINDOW",False);
    pidAtom=XInternAtom(d,"_NET_WM_PID",False);
    XGrabServer(d);Window old=XGetSelectionOwner(d,owner);
    if(old){XMapRaised(d,old);XUngrabServer(d);XCloseDisplay(d);return 0;}
    win=XCreateSimpleWindow(d,DefaultRootWindow(d),42,45,W,H,0,FORE,BG);
    XSetSelectionOwner(d,owner,win,CurrentTime);XUngrabServer(d);
    XStoreName(d,win,"Z50 Retro");XSetWMProtocols(d,win,&wm,1);
    XSizeHints h={.flags=PMinSize|PMaxSize,.min_width=W,.max_width=W,.min_height=H,.max_height=H};
    XSetWMNormalHints(d,win,&h);
    XSelectInput(d,win,ExposureMask|KeyPressMask|ButtonPressMask);
    buf=XCreatePixmap(d,win,W,H,DefaultDepth(d,0));gc=XCreateGC(d,buf,0,NULL);
    draw=XftDrawCreate(d,buf,DefaultVisual(d,0),DefaultColormap(d,0));
    font=XftFontOpenName(d,0,"DejaVu Sans:pixelsize=17");
    bold=XftFontOpenName(d,0,"DejaVu Sans:style=Bold:pixelsize=17");
    if(!draw||!font||!bold)return 3;
    int markfd=open(ACTIVE,O_CREAT|O_WRONLY|O_CLOEXEC,0600);
    if(markfd>=0)close(markfd);
    modeFile(0);
    XSetWindowAttributes at={.override_redirect=True,.event_mask=ExposureMask|ButtonPressMask};
    bar=XCreateWindow(d,DefaultRootWindow(d),44,8,W,60,0,CopyFromParent,InputOutput,CopyFromParent,CWOverrideRedirect|CWEventMask,&at);
    barbuf=XCreatePixmap(d,win,W,60,DefaultDepth(d,0));
    bardraw=XftDrawCreate(d,barbuf,DefaultVisual(d,0),DefaultColormap(d,0));
    if(!bardraw)return 4;
    scan(0);XMapWindow(d,win);redraw();mark("retro.ready");
    while(!done){
        checkLearn();
        int btStatus;
        if(bt>0&&waitpid(bt,&btStatus,WNOHANG)==bt){bt=0;msg=btStatus?"Ошибка запуска Bluetooth":NULL;dirty=1;}
        if(game){
            if(ms()>=nextFocus){track(focused());nextFocus=ms()+150;}
            if(surface)panelTap();
            if(visible&&hideAt&&ms()>=hideAt)toggle(0);
            int status;
            if(waitpid(game,&status,WNOHANG)==game){
                track(0);minimized=0;game=0;sendkeys(0);escapeAt=0;dirty=1;
                msg=status?"Сбой запуска. Журнал /run/user/1000/retro.log":NULL;
                XMapRaised(d,win);XSetInputFocus(d,win,RevertToParent,CurrentTime);mark("retro.return");
            }
        }
        while(XPending(d)){
            XEvent e;XNextEvent(d,&e);
            if(e.type==Expose&&e.xexpose.window==win)dirty=1;
            if(e.type==ClientMessage&&(Atom)e.xclient.data.l[0]==wm){
                if(!game)done=1;
                else if(surface&&focused()==surface){
                    XTestFakeKeyEvent(d,9,True,0);XTestFakeKeyEvent(d,9,False,70);XFlush(d);
                }
            }
            if(game){
                if(minimized && e.xany.window==win){
                    if(e.type==ButtonPress && e.xbutton.button==1 && e.xbutton.y>=298 && e.xbutton.y<342){
                        if(e.xbutton.x>=235 && e.xbutton.x<400)play();
                        else if(e.xbutton.x>=470)kill(game,SIGTERM);
                    }
                    if(e.type==KeyPress && XLookupKeysym(&e.xkey,0)==XK_Return)play();
                    if(e.type==ClientMessage && (Atom)e.xclient.data.l[0]==wm)kill(game,SIGTERM);
                }
                gameEvent(&e);continue;
            }
            if(e.type==ButtonPress){
                int x=e.xbutton.x,y=e.xbutton.y;
                if(editing){if(e.xbutton.button==1)keyClick(x,y);continue;}
                if(e.xbutton.button==4||e.xbutton.button==5){moveby(e.xbutton.button==4?-1:1);continue;}
                if(e.xbutton.button!=1)continue;
                if(y<52&&x>=8&&x<629)scan((x-8)/207);
                if(sys==2&&y>=52&&y<98&&x>=8&&x<248){classic=!classic;dirty=1;msg="У каждого ядра свои сохранения";continue;}
                if(y>=52&&y<98&&x>=255&&x<389){editing=1;dirty=1;msg=NULL;continue;}
                if(y>=52&&y<98&&x>=392){
                    if(bt){msg="Bluetooth уже открывается…";dirty=1;continue;}
                    msg="Запуск Bluetooth…";redraw();XSync(d,False);mark("retro.bt");
                    bt=fork();
                    if(!bt){execl("/usr/bin/python3","python3","-B","/opt/z50/bluetooth.py",(char*)NULL);_exit(127);}
                    msg=bt<0?"Ошибка Bluetooth":"Открываю Bluetooth…";if(bt<0)bt=0;dirty=1;
                }
                if(y>=98&&y<293){int k=idx/ROWS*ROWS+(y-98)/39;if(k<n){idx=k;dirty=1;}}
                if(y>=298&&y<342){
                    if(x<160){profile=(profile+1)%3;releasepad();retry=0;}
                    else if(x<235)moveby(-1);else if(x<400)play();else if(x<470)moveby(1);else done=1;
                }
            }
            if(e.type==KeyPress){
                KeySym k=XLookupKeysym(&e.xkey,0);
                if(editing){if(k==XK_Escape){endLearn(NULL);editing=0;readKeys();}continue;}
                if(k==XK_Up||k==XK_Down)moveby(k==XK_Up?-1:1);
                if(k==XK_Left||k==XK_Right)scan(sys+(k==XK_Left?-1:1));
                if(k==XK_Return)play();
                if(k==XK_Escape)done=1;
            }
        }
        // Only the unoccluded game owns evdev. Menus, Bluetooth and
        // the toolbar use the same pointer and OK logic as the desktop.
        if(surface&&!visible&&fd<0&&ms()>=retry)connectpad();
        if(dirty)redraw();
        struct pollfd pf[2]={{ConnectionNumber(d),POLLIN,0},{fd,POLLIN,0}};
        if(poll(pf,2,learnUntil?50:game?40:300)<0)continue;
        if(fd>=0&&pf[1].revents){
            struct {uint32_t sec,usec;uint16_t kind,code;int32_t val;} ev[64];
            int got=read(fd,ev,sizeof ev);
            if(got<=0){if(!got||errno!=EAGAIN)releasepad();continue;}
            for(int j=0;j<got/(int)sizeof *ev;j++){
                input(ev[j].kind,ev[j].code,ev[j].val);
                if(!ev[j].kind&&!ev[j].code)update();
            }
        }else if(game&&held)update();
    }
    modeFile(0);releasepad();unlink(ACTIVE);XCloseDisplay(d);
    execl("/bin/rm","rm","-rf",RT "cache/retro",(char*)NULL);
    return 0;
}
