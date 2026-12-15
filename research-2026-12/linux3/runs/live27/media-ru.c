#include "start.h"
#include <sys/socket.h>
#include <sys/un.h>
#include <strings.h>
#define CINEMA
#include <X11/Xatom.h>
#include "surface.h"
static int paused,hidden,playing,fd=-1;
static int preview,timeout,frameRate;
static void controls(int show){
    hidden=!show;
    if(fd>=0&&!preview)write(fd,show?"V":"H",1);
}
static int pos,duration,done;
static char file[4096],msg[280],rx[1024];
static size_t used;
#include "preview.h"
#include "movpcm27.h"
static int playable(const char *name){
    const char *p=strrchr(name,'.');
    return p&&(!strcasecmp(p,".mov")||!strcasecmp(p,".mp4"));
}
static void stop(void){
    stopTrack27();
    if(pid>0){kill(-pid,SIGKILL);waitpid(pid,NULL,0);pid=0;}
    if(fd>=0)close(fd);
    fd=-1;used=0;paused=hidden=playing=0;
}
static void play(int t){
    stop();frameRate=0;
    // After a timeout, seeking and replay must not retry the wedged device.
    if(timeout&&!preview)preview=1;
    if(t<0)t=0;
    if(duration&&t>=duration)t=duration>300?duration-300:0;
    pos=t;
    if(preview){startPreview();return;}
    struct sockaddr_un sa={.sun_family=AF_UNIX,.sun_path="/run/z50-control/movie"};
    fd=socket(AF_UNIX,SOCK_STREAM|SOCK_CLOEXEC,0);
    if(fd<0||connect(fd,(void*)&sa,sizeof(sa))<0||dprintf(fd,"%d %s\n",pos,file)<0){
        stop();strcpy(msg,"Нет связи с плеером. Можно открыть в VLC.");return;
    }
    startTrack27(file);
    strcpy(msg,"Чтение с карты… Касание покажет кнопки");
}
static void skip(int dir){
    char *base=strrchr(file,'/');if(!base)return;
    *base=0;DIR *dp=opendir(file);*base++='/';
    if(!dp)return;
    char best[256]={0};struct dirent *e;
    while((e=readdir(dp))){
        const char *n=e->d_name;
        if(*n=='.'||!playable(n)||e->d_type==DT_DIR)continue;
        if(dir*strcasecmp(n,base)<=0)continue;
        if(!*best||dir*strcasecmp(n,best)<0)snprintf(best,sizeof(best),"%s",n);
    }
    closedir(dp);
    if(!*best||base-file+strlen(best)>=sizeof(file)){
        stop();strcpy(msg,dir==1?"Последнее видео":"Первое видео");return;
    }
    strcpy(base,best);duration=0;play(0);
}
static void update(void){
    ssize_t n=read(fd,rx+used,sizeof(rx)-1-used);
    if(n<0&&(errno==EINTR||errno==EAGAIN))return;
    if(n<=0){stop();timeout=1;strcpy(msg,"Нет ответа плеера. Доступен предпросмотр.");return;}
    used+=n;rx[used]=0;
    for(char *p;(p=strchr(rx,'\n'));){
        *p=0;
        if(sscanf(rx,"TOTAL %d %d",&duration,&pos)==2){}
        else if(sscanf(rx,"FPS %d",&frameRate)==1){}
        else if(sscanf(rx,"POS %d",&pos)==1){syncTrack27(pos);if(!playing){playing=1;controls(1);mark("first-pos");}}
        else if(!strcmp(rx,"END")){frameRate=0;stop();pos=0;strcpy(msg,"Конец видео");return;}
        else if(!strcmp(rx,"TIMEOUT")){mark("decoder-timeout");stop();timeout=1;strcpy(msg,"Декодер не ответил. Доступны ключевые кадры.");return;}
        else if(!strcmp(rx,"LIMIT")){stop();strcpy(msg,"Лимит сеанса. Нажмите Смотреть для продолжения.");return;}
        else if(!strcmp(rx,"BUSY")){stop();strcpy(msg,"Видеодекодер занят.");return;}
        else if(!strcmp(rx,"FORMAT")){stop();strcpy(msg,"Формат не поддерживается. Попробуйте VLC.");return;}
        else if(!strcmp(rx,"ERROR")||!strcmp(rx,"FAILED")){stop();strcpy(msg,"Ошибка плеера. Можно открыть в VLC.");return;}
        size_t k=p-rx+1;used-=k;memmove(rx,rx+k,used+1);
    }
    if(used==sizeof(rx)-1)stop();
}
static void paint(void){
    box(0,0,W,H,playing?0x000000:0x0d1821);
    if(preview&&playing&&still){
        XCopyArea(d,still,buf,gc,0,0,PW,PH,0,38);
        if(hidden)goto present;
        label(15,27,680,white,preview==2?"Цвет · программное декодирование":"Предпросмотр · ключевые кадры",1);
    }
    box(0,38,W,48,ink);box(0,334,W,108,ink);
    label(12,69,172,white,strrchr(file,'/')+1,1);
    if(frameRate>0&&!preview){char s[20];snprintf(s,sizeof(s),"%d fps",frameRate);label(185,69,83,white,s,0);}
    button(269,42,105,preview==2?(timeout?"Кадры":"Быстро"):"Цвет",preview==2);
    button(382,42,74,"VLC",0);button(464,42,124,"Свернуть",0);button(596,42,116,"Закрыть",0);
    if(!playing)label(36,234,652,white,msg,0);
    if(timeout&&fd<0)button(155,264,409,"Предпросмотр · медленно",1);
    char tm[100];snprintf(tm,sizeof(tm),"%02d:%02d / %02d:%02d",pos/60000,pos/1000%60,duration/60000,duration/1000%60);
    label(14,365,182,white,tm,1);
    int x=duration>=10?(pos/10)*500/(duration/10):0;
    box(198,352,500,7,muted);box(198,352,x,7,0x5fe4bb);box(192+x,344,12,23,white);
    button(14,386,126,"|‹ Назад",0);button(148,386,96,"−5 с",0);
    button(252,386,216,fd>=0&&!paused?"Пауза":(timeout&&fd<0?"Просмотр":"Смотреть"),1);
    button(476,386,96,"+5 с",0);button(580,386,126,"Далее ›|",0);
present:
    XCopyArea(d,buf,win,gc,0,0,W,H,0,0);
    XFlush(d);
}
static void toggle(void){
    if(fd<0){play(pos);return;}
    paused=!paused;if(paused&&pcm27.dev){pcm27.drop(pcm27.dev);pcm27.prepare(pcm27.dev);track27.limit=0;}if(preview){if(pid>0)kill(-pid,paused?SIGSTOP:SIGCONT);return;}write(fd,paused?"P":"R",1);if(paused)controls(1);
}
static void click(int x,int y){
    if(timeout&&fd<0&&y>=264&&y<=310&&x>=155&&x<564){preview=1;play(pos);return;}
    if(fd>=0&&(hidden||(y>=86&&y<334))){
        if(playing)controls(hidden);return;
    }
    if(y<86&&x>=596)done=1;
    else if(y<86&&x>=464){
        stop();strcpy(msg,"Пауза · нажмите Смотреть");XIconifyWindow(d,win,DefaultScreen(d));
    }else if(y<86&&x>=382){
        stop();XCloseDisplay(d);
        execl("/opt/z50/vlc-lite","vlc-lite",file,(char*)0);
        _exit(1);
    }else if(y>=38&&y<86&&x>=269&&x<374){
        preview=preview==2?(timeout?1:0):2;play(pos);
    }else if(y>=334&&y<=381&&duration&&x>=185){
        if(x<198)x=198;if(x>698)x=698;
        play((x-198)*(duration/10)/50);
    }else if(y>=382){
        if(x<144)skip(-1);else if(x<248)play(pos-5000);
        else if(x<472)toggle();else if(x<576)play(pos+5000);else skip(1);
    }
}
int main(int argc,char **argv){
    if(argc==2&&!strcmp(argv[1],"--frames"))return frames(0);
    if(argc==2&&!strcmp(argv[1],"--color-frames"))return frames(1);
    if(argc<2)execl("/opt/z50/quick","quick","files","--movies",(char*)0);
    if(argc<2)return 1;
    if(!playable(argv[1])||strncmp(argv[1],"/media/Card/",12)||strchr(argv[1],'\n')||strlen(argv[1])>=4000){
        execl("/opt/z50/vlc-lite","vlc-lite",argv[1],(char*)0);return 1;
    }
    signal(SIGPIPE,SIG_IGN);strcpy(file,argv[1]);
    init_window("Z50 Video");
    preview=getenv("Z50_PREVIEW")!=NULL;
    play(0);paint();mark("media-ready");
    while(!done){
        struct pollfd fds[2]={{ConnectionNumber(d),POLLIN,0},{preview&&paused?-1:fd,POLLIN,0}};
        int feed=pcm27.dev&&playing&&!paused;
        if(!XPending(d)&&poll(fds,2,feed?12:-1)<0)continue;
        if(feed)pumpTrack27();
        if(fds[1].revents){
            if(preview){showPreview();if(!received||fd<0)paint();}
            else {
                int oldSecond=pos/1000,wasPlaying=playing,oldRate=frameRate;
                int oldTick=pos/250;
                update();
                if(!hidden && (fd<0 || wasPlaying!=playing || oldRate!=frameRate ||
                    oldSecond!=pos/1000 || oldTick!=pos/250))paint();
            }
        }
        while(XPending(d)){
            XEvent e;XNextEvent(d,&e);
            if(e.type==ClientMessage&&(Atom)e.xclient.data.l[0]==closemsg)done=1;
            if(e.type==UnmapNotify&&fd>=0){stop();strcpy(msg,"Пауза · нажмите Смотреть");}
            if(e.type==ButtonPress)click(e.xbutton.x,e.xbutton.y);
            if(e.type==KeyPress){
                KeySym k=XLookupKeysym(&e.xkey,0);
                if(k==XK_Escape||k==XK_q)done=1;
                if(k==XK_space||k==XK_Return)toggle();
                if(k==XK_Left||k==XK_Right)play(pos+(k==XK_Left?-5000:5000));
                if(k==XK_Page_Down||k==XK_Page_Up)skip(k==XK_Page_Down?1:-1);
            }
            if(e.type==Expose){XCopyArea(d,buf,win,gc,0,0,W,H,0,0);XFlush(d);}
            if(e.type==MapNotify||e.type==KeyPress||e.type==ButtonPress)paint();
        }
    }
    stop();XCloseDisplay(d);return 0;
}
