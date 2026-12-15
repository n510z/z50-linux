/* Mega Drive cartridge player. Reuse the B2 RGB565 socket, X11 controls
 * and nonblocking PCM queue. Only the desktop process owns the LCD. */
#include "start.h"
#include "pcm27.h"
#undef Status /* Xlib macro collides with the Z80 state field. */
#include <pico/pico_int.h>
#include <sys/socket.h>
#include <sys/un.h>
extern Bool XkbSetDetectableAutoRepeat(Display*,Bool,Bool*);
static Display *display;
static Window window;
static XImage *image;
static Atom wmdelete,netstate,netfull;
static unsigned w=720,h=480,keys,pressed,rendered;
static int want_video,paused,alt;
static volatile sig_atomic_t quit;
static uint32_t rgb[65536];
static void stop_core(int sig){quit=1;}
static int64_t now_us(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return (int64_t)t.tv_sec*1000000+t.tv_nsec/1000;
}
#include "audio_queue31.h"
static uint16_t pixels[320*256];
static int16_t soundbuf[2048];
static unsigned cols=320,rows=224,topLine=8;
void emu_video_mode_change(int top,int height,int left,int width){
    if(top>=0 && (height==224 || height==240) && top+height<=256 &&
       !left && (width==256 || width==320)){
        topLine=top;rows=height;cols=width;
    }
}
static void pushSound(int bytes){
    if(bytes>0 && bytes<=sizeof(soundbuf) && !(bytes&3))samples27(soundbuf,bytes/4);
}
void *plat_mmap(unsigned long addr,size_t size,int exec,int fixed){
    return exec || fixed ? NULL : calloc(1,size);
}
void *plat_mremap(void *ptr,size_t old,size_t size){return realloc(ptr,size);}
void plat_munmap(void *ptr,size_t size){free(ptr);}
void lprintf(const char *fmt,...){}
/* No optical media or expansion BIOS in the cartridge frontend. */
int mp3_get_bitrate(void *f,int size){return 0;}
void mp3_start_play(void *f,int pos){}
void mp3_update(s32 *buf,int len,int stereo){}
int ogg_get_length(void *f){return 0;}
void ogg_start_play(void *f,int pos){}
void ogg_stop_play(void){}
void ogg_update(s32 *buf,int len,int stereo){}
void emu_32x_startup(void){}
void *p32x_bios_g,*p32x_bios_m,*p32x_bios_s;
#include "md_tune.h"
static int lcd=-1;
static uint16_t frames565[2][256*240];
static unsigned slot;
static unsigned direct,discarded,duplicates;

static int64_t lastSent;
static void connect_lcd(void){
    const struct sockaddr_un addr={.sun_family=AF_UNIX,.sun_path="/run/z50-control/snes27"};
    lcd=socket(AF_UNIX,SOCK_DGRAM|SOCK_CLOEXEC|SOCK_NONBLOCK,0);
    if(lcd>=0 && connect(lcd,(const struct sockaddr*)&addr,sizeof(addr))<0){close(lcd);lcd=-1;}
}
static void video(const void *src,unsigned width,unsigned height,size_t pitch){
    if(!src||(width!=256 && width!=320)||!height||height>240||pitch<width*2)return;
    const unsigned lines=height;
    unsigned top=(240-lines)/2;
    if(lcd>=0 && w==720 && h==480){
        uint16_t *buf=frames565[slot];
        const size_t bytes=sizeof(frames565[0]);
        if(top)memset(buf,0,top*512);
        if(lines+top<240)memset(buf+(lines+top)*256,0,(240-lines-top)*512);
        for(unsigned y=0;y<lines;y++){
            const uint16_t *row=(const void*)((const char*)src+y*pitch);
            md_row(buf+256*(top+y),row,width);
        }
        int64_t t=now_us();
        if(lastSent && t-lastSent<160000 && !pressed && !memcmp(frames565[slot^1],buf,bytes)){
            duplicates++;return;
        }
        if(send(lcd,buf,bytes,MSG_DONTWAIT|MSG_NOSIGNAL)==(ssize_t)bytes){
            /* send copied the packet. Keep this buffer for comparison until
             * the next successful send, even if a later send is busy. */
            slot^=1;lastSent=t;direct++;rendered++;return;
        }
        if(errno==EAGAIN||errno==ENOBUFS||errno==EINTR){discarded++;return;}
        close(lcd);lcd=-1;
    }
    for(unsigned y=0;y<240;y++){
        uint32_t *dst=(uint32_t*)(image->data+y*image->bytes_per_line);
        if(y<(unsigned)top||y>=top+lines){memset(dst,0,1024);continue;}
        const uint16_t *row=(const uint16_t*)((const char*)src+(y-top)*pitch);
        if(width==256){for(int x=0;x<256;x++)dst[x]=rgb[row[x]];}
        else for(int x=0;x<256;x++)dst[x]=rgb[row[(x*width)>>8]];
    }
    XPutImage(display,window,DefaultGC(display,0),image,0,0,((int)w-256)/2,((int)h-240)/2,256,240);
    XFlush(display);rendered++;
}
static void resize_game(void){
    XEvent ev={0};ev.type=ClientMessage;
    ev.xclient.window=window;ev.xclient.message_type=netstate;ev.xclient.format=32;
    ev.xclient.data.l[0]=2;ev.xclient.data.l[1]=netfull;ev.xclient.data.l[3]=1;
    XSendEvent(display,DefaultRootWindow(display),False,SubstructureRedirectMask|SubstructureNotifyMask,&ev);
    XFlush(display);
}
static void events(void){
    static const unsigned char code[]={111,116,113,114,52,53,38,36,25,39,24,23};
    while(XPending(display)){
        XEvent ev;XNextEvent(display,&ev);
        if(ev.type==ClientMessage && (Atom)ev.xclient.data.l[0]==wmdelete)quit=1;
        if(ev.type==ConfigureNotify){w=ev.xconfigure.width;h=ev.xconfigure.height;}
        if(ev.type==FocusOut && ev.xfocus.mode==NotifyNormal){keys=pressed=0;alt=0;paused=1;}
        if(ev.type==FocusIn && ev.xfocus.mode==NotifyNormal)paused=0;
        if(ev.type==UnmapNotify){paused=1;keys=pressed=0;}
        if(ev.type!=KeyPress && ev.type!=KeyRelease)continue;
        unsigned k=ev.xkey.keycode;
        int down=ev.type==KeyPress;
        if(k==9&&down)quit=1;
        if(k==64)alt=down;
        if(k==36&&alt){if(down)resize_game();continue;}
        for(unsigned j=0;j<12;j++)if(k==code[j]){
            if(down){if(!(keys&(1u<<j)))pressed|=1u<<j;keys|=1u<<j;}else keys&=~(1u<<j);
        }
    }
}
static int setup(void){
    display=XOpenDisplay(NULL);if(!display||DefaultDepth(display,0)!=24)return 0;
    /* Suppress X11's synthetic release/press pairs on this connection only. */
    Bool detectable=False;
    XkbSetDetectableAutoRepeat(display,True,&detectable);
    window=XCreateSimpleWindow(display,DefaultRootWindow(display),160,80,400,300,0,0,0);
    XSelectInput(display,window,KeyPressMask|KeyReleaseMask|StructureNotifyMask|FocusChangeMask);
    XStoreName(display,window,"Z50 Mega Drive");
    wmdelete=XInternAtom(display,"WM_DELETE_WINDOW",False);
    XSetWMProtocols(display,window,&wmdelete,1);
    unsigned long pid=getpid();
    XChangeProperty(display,window,XInternAtom(display,"_NET_WM_PID",False),6,32,PropModeReplace,(unsigned char*)&pid,1);
    netstate=XInternAtom(display,"_NET_WM_STATE",False);
    netfull=XInternAtom(display,"_NET_WM_STATE_FULLSCREEN",False);
    XChangeProperty(display,window,netstate,4,32,PropModeReplace,(unsigned char*)&netfull,1);
    image=XCreateImage(display,DefaultVisual(display,0),24,ZPixmap,0,NULL,256,240,32,0);
    if(!image||image->bits_per_pixel!=32||image->byte_order!=LSBFirst)return 0;
    image->data=calloc(240,image->bytes_per_line);if(!image->data)return 0;
    for(unsigned i=0;i<65536;i++){
        unsigned r=i>>11,g=(i>>5)&63,b=i&31;
        rgb[i]=((r*255/31)<<16)|((g*255/63)<<8)|(b*255/31);
    }
    XMapRaised(display,window);XFlush(display);return 1;
}
int main(int argc,char **argv){
    if(argc!=2)return 2;
    int fd=open(argv[1],O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
    struct stat st;
    if(fd<0||fstat(fd,&st)||!S_ISREG(st.st_mode)||st.st_size<32768||st.st_size>8*1024*1024+512)return 3;
    size_t bytes=st.st_size;
    void *rom=mmap(NULL,bytes,PROT_READ,MAP_PRIVATE,fd,0);
    close(fd);if(rom==MAP_FAILED)return 4;
    uint64_t id=14695981039346656037ULL;
    for(size_t i=0;i<bytes;i++)id=(id^((const uint8_t*)rom)[i])*1099511628211ULL;
    int assist=bytes==524288 && id==0x7251c702939975bbULL;
    struct roll_state roll={0};
    unsigned rawSeen=0,rollStarts=0,downTicks=0;
    if(assist)mark("md.roll");
    char save[64];snprintf(save,sizeof(save),"md-%016llx.srm",(unsigned long long)id);
    PicoIn.opt=POPT_EN_STEREO|POPT_EN_FM|POPT_EN_PSG|POPT_EN_Z80|POPT_ACC_SPRITES|POPT_DIS_32C_BORDER;
    PicoIn.autoRgnOrder=0x184;
    PicoIn.sndRate=16020;
    PicoInit();
    unsigned char *cart=NULL;
    unsigned cartSize=0;
    if(PicoCartLoad(NULL,rom,bytes,&cart,&cartSize,0) || PicoCartInsert(cart,cartSize,""))return 5;
    munmap(rom,bytes);
    PicoSetInputDevice(0,PICO_INPUT_PAD_6BTN);
    PicoSetInputDevice(1,PICO_INPUT_NOTHING);
    PicoLoopPrepare();
    PicoDrawSetOutFormat(PDF_RGB555,0); /* RGB565 on this target */
    PicoDrawSetOutBuf(pixels,320*2);
    if(!setup())return 5;
    size_t size=Pico.sv.size;
    void *ram=Pico.sv.data;
    if(!ram||size>131072)size=0;
    unsigned char *original=size?malloc(size):NULL;
    if(size && !original)return 6;
    if(size){
        fd=open(save,O_RDONLY|O_NOFOLLOW);
        if(fd>=0){
            if(fstat(fd,&st)||st.st_size!=size||read(fd,original,size)!=(ssize_t)size)return 7;
            close(fd);memcpy(ram,original,size);
        }else if(errno!=ENOENT)return 7;
        memcpy(original,ram,size);
    }
    (void)audio; /* shared queue also supports single-sample callbacks */
    connect_lcd();
    if(!open27(16020))mark("md.pcm-off");
    else{
        PicoIn.sndOut=soundbuf;
        PicoIn.writeSound=pushSound;
    }
    PsndRerate(0);
    fprintf(stderr,"MD hz=%d audio=%d queue=%u\n",Pico.m.pal?50:60,!!pcm27.dev,CAP31);
    signal(SIGTERM,stop_core);signal(SIGINT,stop_core);
    int period=Pico.m.pal?20000:16667;
    int64_t next=now_us(),start=next;
    unsigned frames=0,skips=0,late=0,padSeen=0;
    int64_t lastVideo=next-2*period;
    mark("md.start");
    int audioPaused=0;int64_t longest=0,lastShown=0,worstCore=0;unsigned edges=0;
    while(!quit){
        events();if(quit)break;
        if(paused && !audioPaused && pcm27.dev){
            queue31.head=queue31.used=queue31.ticks=0;
            pcm27.drop(pcm27.dev);
            if(pcm27.prepare(pcm27.dev)<0)close27();
        }
        audioPaused=paused;
        if(paused){
            roll=(struct roll_state){0};
            usleep(25000);next=start=now_us();frames=rendered=0;
            lastSent=lastShown=longest=worstCore=0;lastVideo=next-2*period;
            skips=edges=duplicates=direct=discarded=late=0;
            continue;
        }
        int64_t diff=next-now_us();
        if(diff>0){usleep((unsigned)diff);events();if(quit||paused)continue;}
        int64_t lag=now_us()-next;
        // Never let statistics reset the game clock. Allow a normal render
        // after a single late tick. Recover without a burst of catch-up frames.
        if(lag>=period)late++;
        // Input and sound still advance on every tick.
        int64_t elapsed=now_us()-lastVideo;
        unsigned raw=keys|pressed;
        unsigned pad=md_input(&roll,assist,raw,pressed);
        rawSeen|=raw;
        if(assist && (pressed&(MD_X|MD_Z)) && roll.remaining)rollStarts++;
        if(pad&MD_DOWN)downTicks++;
        unsigned edge=pressed|((pad&~PicoIn.pad[0])&MD_DOWN);
        want_video=md_show(lag,elapsed,period,skips,edge);
        if(pressed)edges++;
        if(want_video){skips=0;lastVideo=now_us();}else skips++;
        if(queue31.used)flush31();
        int64_t before=now_us();unsigned oldRendered=rendered;
        PicoIn.pad[0]=pad;
        padSeen|=PicoIn.pad[0];
        PicoIn.skipFrame=!want_video;
        PicoFrame();
        if(want_video)video(pixels+320*topLine,cols,rows,640);
        pressed=0;frames++;next+=period;
        int64_t now=now_us();
        if(now-before>worstCore)worstCore=now-before;
        if(rendered!=oldRendered){
            if(lastShown && now-lastShown>longest)longest=now-lastShown;
            lastShown=now;
        }
        /* Bound the debt but never hide the next recovery tick by resetting lag. */
        if(now-next>2*period)next=now-period;
        if(now-start>=5000000){
            fprintf(stderr,"MD ms=%ld frames=%u displayed=%u target=%d direct=%u busy=%u late=%u\n",(long)((now-start)/1000),frames,rendered,period==20000?50:60,direct,discarded,late);
            fprintf(stderr,"MD timing core_max_us=%ld gap_us=%ld presses=%u same=%u\n",(long)worstCore,(long)longest,edges,duplicates);
            worstCore=longest=0;edges=duplicates=0;
            if(pcm27.dev){
                fprintf(stderr,"MD PCM queued=%u dropped=%u\n",queue31.used,queue31.dropped);
                queue31.dropped=0;
            }
            frames=rendered=direct=discarded=late=0;start=now;
        }
    }
    fprintf(stderr,"MD input=%03x raw=%03x rolls=%u down=%u\n",padSeen,rawSeen,rollStarts,downTicks);
    int rc=0;
    if(size && memcmp(original,ram,size)){
        char tmp[]="md-save-XXXXXX";
        fd=mkstemp(tmp);
        if(fd<0||write(fd,ram,size)!=(ssize_t)size||fsync(fd)||close(fd)||rename(tmp,save))rc=8;
        if(rc && fd>=0)unlink(tmp);
    }
    close27();
    if(lcd>=0)close(lcd);
    PicoExit();XCloseDisplay(display);
    return rc;
}
