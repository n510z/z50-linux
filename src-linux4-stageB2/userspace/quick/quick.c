#include "start.h"
#define PREFS_ONLY
#include "pcm27.h"
#include <X11/XKBlib.h>
// Xft public ABI. Font objects are opaque, no direct dependency on FreeType.
typedef struct {unsigned long pixel; XRenderColor color;} Ink;
extern void *XftDrawCreate(Display*,Drawable,Visual*,Colormap);
extern void *XftFontOpenName(Display*,int,const char*);
extern void XftDrawStringUtf8(void*,const Ink*,void*,int,int,const unsigned char*,int);
extern Bool XftDrawSetClipRectangles(void*,int,int,const XRectangle*,int);
enum {W=650,H=366,ROWS=6,white=0xffffff,ink=0x17334a,muted=0x536c7a,
      teal=0x00695f,pale=0xe0f4ef,bg=0xf1f5f8,line=0xd8e3e8};
static Display *d;
static Window win;
static Pixmap buf;
static GC gc;
static void *draw,*font,*bold;
static int files,sel,offset,done,hidden,mode,repeat,probing;
static char status[520];
static const char pref_ru[]="/home/desktop/.z50-ru";
static int russian;
static int hasPCM;
static unsigned level;
static const char *home="/home/desktop",*card="/media/Card";
static DIR *dir;
static char **names;
static int count,capacity,tab;
static int cached=-1,valid[ROWS];
static struct stat meta[ROWS];
static char cwd[4096];
static void details(void){
    if(cached==offset)return;
    cached=offset;
    for(int i=0;i<ROWS&&offset+i<count;i++)valid[i]=!stat(names[offset+i],&meta[i]);
}
static const char *speeds[]={"Точно","Обычно","Быстро"};
static const char *prefs[]={"Wi-Fi","Bluetooth","Клавиатура","Экран","Мышь","Дополнительно · XFCE"};
static const char *cmds[]={"wifi","bt","settings-keyboard","settings-display","settings-mouse","settings"};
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
static void button(int x,int y,int w,const char *s,int active){
    box(x,y,w,40,active?teal:white);
    label(x+11,y+27,w-17,active?white:ink,s,1);
}
static void error_msg(void){snprintf(status,sizeof(status),"Ошибка • %s",strerror(errno));}
static void launch(const char *app,const char *arg){
    if(probing)return;
    pid_t pid=fork();
    if(pid==0){
        if(!strcmp(app,"panel"))execl("/bin/sh","sh","/opt/z50/launch.sh",arg,(char*)0);
        else if(!strcmp(app,"select"))execlp("thunar","thunar","--select",arg,(char*)0);
        else if(!strcmp(app,"vlc"))execl("/opt/z50/media","media",arg,(char*)0);
        else execlp(app,app,arg,(char*)0);
        _exit(127);
    }
    if(pid<0)error_msg();
    else strcpy(status,"Запуск приложения…");
}
// Read one page plus one entry ahead. No recursive scans or metadata for off-screen names.
static void fill(void){
    while(dir && count<=offset+ROWS){
        errno=0;
        struct dirent *e=readdir(dir);
        if(!e){
            if(errno)error_msg();
            closedir(dir);dir=NULL;break;
        }
        const char *n=e->d_name;
        if(!strcmp(n,".")||!strcmp(n,"..")||(!hidden&&*n=='.'))continue;
        if(count==capacity){
            capacity+=128;
            char **list=realloc(names,capacity*sizeof(*names));
            if(!list)exit(2);
            names=list;
        }
        if(!(names[count]=strdup(n)))exit(2);
        count++;
    }
}
static void enter(const char *path){
    DIR *next=opendir(path);
    if(!next){error_msg();return;}
    if(fchdir(dirfd(next))){error_msg();closedir(next);return;}
    if(dir)closedir(dir);
    for(int i=0;i<count;i++)free(names[i]);
    cached=-1;
    if(!getcwd(cwd,sizeof(cwd)))strcpy(cwd,"?");
    sel=offset=count=0;dir=next;status[0]=0;
    fill();
}
static void page(int delta){
    int n=offset+delta*ROWS;
    if(n<0||n>=count)return;
    offset=sel=n;status[0]=0;fill();
}
static void open_item(void){
    if(sel>=count)return;
    struct stat st;
    const char *s=names[sel];
    if(stat(s,&st)){error_msg();return;}
    if(S_ISDIR(st.st_mode)){enter(s);return;}
    if(!S_ISREG(st.st_mode)){strcpy(status,"Только обычные файлы");return;}
    char *p=realpath(s,NULL);
    if(!p){error_msg();return;}
    const char *ext=strrchr(s,'.');
    if(ext&&(!strcasecmp(ext,".mp4")||!strcasecmp(ext,".mov")||!strcasecmp(ext,".mkv")||
      !strcasecmp(ext,".mp3")||!strcasecmp(ext,".avi")||!strcasecmp(ext,".wav")))launch("vlc",p);
    else launch("select",p);
    free(p);
}
static void paint_files(void){
    char msg[96];details();
    button(10,8,92,"Вверх",0);
    button(108,8,100,"Карта",0);
    button(214,8,104,"Домой",0);
    button(324,8,135,"Скрытые",hidden);
    button(465,8,175,"Thunar  ↗",0);
    label(16,74,610,muted,cwd,0);
    for(int i=0;i<ROWS&&offset+i<count;i++){
        int idx=offset+i,y=84+i*38;
        struct stat st=meta[i];
        int ok=valid[i],folder=ok&&S_ISDIR(st.st_mode);
        box(10,y,542,37,idx==sel?pale:white);
        if(idx==sel)box(10,y,4,37,teal);
        if(folder){box(25,y+10,11,4,teal);box(25,y+13,21,15,teal);}
        else {box(27,y+9,16,20,muted);box(30,y+15,10,2,white);box(30,y+20,8,2,white);}
        label(57,y+25,351,ink,names[idx],0);
        if(!ok||folder)strcpy(msg,ok?"Папка   ›":"—");
        else {
            unsigned long long size=st.st_size;
            if(size>=1048576)snprintf(msg,sizeof(msg),"%llu МБ",size>>20);
            else snprintf(msg,sizeof(msg),"%llu КБ",(size+1023)>>10);
        }
        label(419,y+25,129,muted,msg,0);
    }
    if(!count)label(28,122,480,muted,"Папка пуста",0);
    button(562,84,78,"  ↑",offset>0);
    button(562,270,78,"  ↓",count>offset+ROWS);
    snprintf(msg,sizeof(msg),"  %d",1+offset/ROWS);
    label(568,205,70,muted,msg,1);
    label(14,344,441,muted,*status?status:count?names[sel]:"",0);
    button(470,318,170,"Открыть  ›",1);
}
static const char *options[][3]={
    {"","",""},{"","",""},{"","",""},
    {"Выкл.","Обычный","Быстрый"},
    {"Никогда","2 минуты","5 минут"},
    {"Точно","Обычно","Быстро"}};
static const char *info[]={"","Wi-Fi","Bluetooth","Повтор клавиш X11","Гашение экрана X11","Ускорение мыши X11"};
static int choice[6]={0,0,0,-1,-1,-1};
static void apply_option(int i){
    choice[tab]=i;
    if(tab==3){
        repeat=i!=0;
        if(!repeat)XAutoRepeatOff(d);
        else{XAutoRepeatOn(d);XkbSetAutoRepeatRate(d,XkbUseCoreKbd,i==1?500:270,i==1?40:25);}
    }
    if(tab==4)XSetScreenSaver(d,i*120+(i==2?60:0),0,PreferBlanking,AllowExposures);
    if(tab==5)XChangePointerControl(d,True,True,1+i,1,i?3:0);
    strcpy(status,"Применено в текущем сеансе X11");
}
static void paint_tab(void){
    button(14,10,154,"‹  Назад",0);
    label(190,37,434,ink,info[tab],1);
    if(tab<=2){
        label(20,103,602,ink,tab==1?"Подключение к сети и список точек доступа":"Поиск устройств и сопряжение",0);
        button(16,134,423,tab==1?"Открыть управление Wi-Fi":"Открыть управление Bluetooth",1);
    }else{
        for(int i=0;i<3;i++)button(14+i*210,95,202,options[tab][i],choice[tab]==i);
        label(18,184,608,muted,tab==5?"Для кнопок камеры выберите скорость на главной.":"Настройки действуют до перезагрузки.",0);
        button(14,232,408,"Дополнительные параметры XFCE",0);
    }
    label(18,347,610,muted,status,0);
}
static void paint_prefs(void){
    label(22,36,275,teal,"Управление камерой",1);
    button(307,7,150,"English",!russian);
    button(465,7,170,"Русский",russian);
    box(14,52,622,60,white);
    label(26,89,222,ink,"Скорость курсора",0);
    for(int i=0;i<3;i++)button(248+128*i,62,122,speeds[i],i==mode);
    box(14,120,622,60,white);
    if(hasPCM){
        char volume[44];snprintf(volume,sizeof(volume),"Звук %u/30",level);
        label(26,157,146,ink,volume,0);
        button(174,130,58,"−",0);button(238,130,58,"+",0);
        label(310,157,145,ink,"Повтор",0);
    }else label(26,157,400,ink,"Автоповтор клавиш X11",0);
    button(462,130,158,repeat?"Включён":"Выключен",repeat);
    for(int i=0;i<6;i++)button(14+i%2*316,194+i/2*45,306,prefs[i],0);
    label(21,353,605,muted,*status?status:"Изменения действуют до выключения",0);
}
static void paint(void){
    box(0,0,W,H,bg);
    if(files)paint_files();else if(tab)paint_tab();else paint_prefs();
    XSetWindowBackgroundPixmap(d,win,buf);
    XCopyArea(d,buf,win,gc,0,0,W,H,0,0);
    XFlush(d);
}
static void speed(int m){
    if(m<0||m>2)return;
    char tmp[]="/run/user/1000/.speed-XXXXXX";
    int fd=mkstemp(tmp);
    if(fd<0){error_msg();return;}
    char b='0'+m;
    int ok=write(fd,&b,1)==1;
    close(fd);
    if(!ok||rename(tmp,"/run/user/1000/pointer-speed")){error_msg();unlink(tmp);return;}
    mode=m;
    strcpy(status,"Скорость изменится при следующем нажатии");
}
static void click(int x,int y){
    status[0]=0;
    if(tab){
        if(y<56&&x<170)tab=0;
        else if(tab<=2&&y>=134&&y<174&&x<440)launch("panel",cmds[tab-1]);
        else if(tab>=3&&y>=95&&y<135&&x>=14&&x<644)apply_option((x-14)/210);
        else if(tab>=3&&y>=232&&y<272&&x<422)launch("panel",cmds[tab-1]);
        return;
    }
    if(!files){
        if(y>=7&&y<47&&((x>=307&&x<457)||(x>=465&&x<635))){
            int ru=x>=465;
            if(ru!=russian && (ru?mkdir(pref_ru,0700):rmdir(pref_ru))<0){error_msg();return;}
            russian=ru;
            strcpy(status,"Язык изменится после перезапуска Linux");
            return;
        }
        if(y>=62&&y<102&&x>=248&&x<632)speed((x-248)/128);
        if(hasPCM&&y>=130&&y<170&&x>=174&&x<296){
            int next=(int)volume27()+(x<235?-1:1);
            unsigned char v=next<0?0:next>30?30:next;
            int f=open(VOLUME_FILE,O_WRONLY|O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK);
            if(f<0){error_msg();return;}
            int ok=pwrite(f,&v,1,0)==1;close(f);
            if(!ok){error_msg();return;}
            level=v;strcpy(status,"Громкость меняется сразу");
            return;
        }
        if(y>=130&&y<170&&x>=462&&x<620){
            repeat=!repeat;
            if(repeat)XAutoRepeatOn(d);else XAutoRepeatOff(d);
        }
        if(y>=194&&y<329&&x>=14&&x<636){
            int i=(y-194)/45*2+(x>=330);
            if(i==5)launch("panel",cmds[i]);
            else if(i<2)launch("panel",cmds[i]);
            else tab=i+1;
        }
    }else if(y<52){
        if(x<105)enter("..");
        else if(x<211)enter(card);
        else if(x<321)enter(home);
        else if(x<462){hidden=!hidden;enter(".");}
        else launch("thunar",".");
    }else if(y>=318&&x>=470)open_item();
    else if(x>=562&&y>=84&&y<310){if(y<124)page(-1);if(y>=270)page(1);}
    else if(x>=10&&x<552&&y>=84&&y<312){
        int n=offset+(y-84)/38;
        if(n<count){
            struct stat st;
            if(!stat(names[n],&st)&&S_ISDIR(st.st_mode))enter(names[n]);
            else if(sel==n)open_item();else sel=n;
        }
    }
}
static void key(KeySym k){
    if(tab&&k==XK_Escape){tab=0;status[0]=0;return;}
    if(k==XK_Escape||k==XK_q)done=1;
    if(!files)return;
    switch(k){
    case XK_Return:open_item();break;
    case XK_BackSpace:enter("..");break;
    case XK_Page_Up:page(-1);break;
    case XK_Page_Down:page(1);break;
    case XK_Up:if(sel>0&&--sel<offset)offset-=ROWS;break;
    case XK_Down:if(sel+1<count&&++sel>=offset+ROWS){offset+=ROWS;fill();}break;
    case XK_F5:enter(".");break;
    }
}

int main(int argc,char **argv){
    russian=access(pref_ru,F_OK)==0;
    hasPCM=canPlay31();
    if(hasPCM)level=volume27();
    files=argc>1&&!strcmp(argv[1],"files");
    probing=argc>2&&!strcmp(argv[2],"--probe");
    signal(SIGCHLD,SIG_IGN);
    d=XOpenDisplay(NULL);
    if(!d)return 2;
    Window root=DefaultRootWindow(d);
    const char *title=files?"Quick Files":"Quick Settings";
    Atom owner=XInternAtom(d,files?"_Z50_FILES":"_Z50_SETTINGS",False);
    XGrabServer(d);
    Window old=XGetSelectionOwner(d,owner);
    if(old&&!probing){
        XUngrabServer(d);
        XEvent msg={0};
        msg.xclient=(XClientMessageEvent){.type=ClientMessage,.window=old,.format=32,
            .message_type=XInternAtom(d,"_NET_ACTIVE_WINDOW",False),.data.l={2,CurrentTime}};
        XSendEvent(d,root,False,SubstructureRedirectMask|SubstructureNotifyMask,&msg);
        XCloseDisplay(d);return 0;
    }
    win=XCreateSimpleWindow(d,root,30,43,W,H,0,ink,bg);
    if(!probing)XSetSelectionOwner(d,owner,win,CurrentTime);
    XUngrabServer(d);
    XStoreName(d,win,title);
    XSizeHints h={.flags=PMinSize|PMaxSize,.min_width=W,.max_width=W,.min_height=H,.max_height=H};
    XSetWMNormalHints(d,win,&h);
    Atom closemsg=XInternAtom(d,"WM_DELETE_WINDOW",False);
    XSetWMProtocols(d,win,&closemsg,1);
    XSelectInput(d,win,ExposureMask|ButtonPressMask|KeyPressMask);
    buf=XCreatePixmap(d,win,W,H,DefaultDepth(d,0));
    gc=XCreateGC(d,buf,0,NULL);
    draw=XftDrawCreate(d,buf,DefaultVisual(d,0),DefaultColormap(d,0));
    font=XftFontOpenName(d,0,"DejaVu Sans:pixelsize=18");
    bold=XftFontOpenName(d,0,"DejaVu Sans:style=Bold:pixelsize=18");
    if(!draw||!font||!bold)return 3;
    if(files)enter(argc>2&&!strcmp(argv[2],"--movies")&&!access("/media/Card/DCIM",R_OK|X_OK)?"/media/Card/DCIM":access(card,R_OK|X_OK)?home:card);
    else{
        XKeyboardState state;
        XGetKeyboardControl(d,&state);
        repeat=state.global_auto_repeat;
        mode=1;
        int fd=open("/run/user/1000/pointer-speed",O_RDONLY|O_NONBLOCK|O_NOFOLLOW);
        if(fd>=0){
            char c;
            if(read(fd,&c,1)==1&&c>='0'&&c<='2')mode=c-'0';
            close(fd);
        }
    }
    XSetGraphicsExposures(d,gc,False);
    // Map the completed first page. Expose restores the existing server pixmap.
    paint();
    XMapWindow(d,win);
    int first=1;
    while(!done){
        XEvent ev;
        if(!files && hasPCM && !XPending(d)){
            struct pollfd p={.fd=ConnectionNumber(d),.events=POLLIN};
            if(poll(&p,1,200)<=0){
                unsigned v=volume27();
                if(v!=level){level=v;paint();XCopyArea(d,buf,win,gc,0,0,W,H,0,0);XFlush(d);}
                continue;
            }
        }
        XNextEvent(d,&ev);
        if(ev.type==ClientMessage&&(Atom)ev.xclient.data.l[0]==closemsg)break;
        if(ev.type==ButtonPress){
            XButtonEvent b=ev.xbutton;
            if(b.button==Button1)click(b.x,b.y);
            else if(files&&(b.button==4||b.button==5))page(b.button==4?-1:1);
        }else if(ev.type==KeyPress)key(XLookupKeysym(&ev.xkey,0));
        else if(ev.type!=Expose||ev.xexpose.count)continue;
        if(ev.type!=Expose)paint();
        if(first){
            first=0;
            XSync(d,False);
            mark(files?"files-ready":"settings-ready");
            if(probing){
                if(files)fprintf(stderr,"visible=%d\n",count>ROWS?ROWS:count);
                usleep(350000);
                break;
            }
        }
    }
    XCloseDisplay(d);
    return 0;
}
