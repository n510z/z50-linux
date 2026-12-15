/* Z50: minimal X11 frontend for the RGB565 Snes9x 2005 core. No SDL or
 * resident services. Fullscreen is scaled by the LCD owner, not Xvfb. */
#include "start.h"
#include <libretro.h>
#include "pcm27.h"
int z50_pcm_enabled(void){return pcm27.dev!=NULL;}
#include <sys/socket.h>
#include <sys/un.h>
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
static bool environment(unsigned op,void *out){
    switch(op){
    case RETRO_ENVIRONMENT_GET_AUDIO_VIDEO_ENABLE:
        *(int*)out=want_video|(z50_pcm_enabled()?2:0);return true;
    case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:
        return *(enum retro_pixel_format*)out==RETRO_PIXEL_FORMAT_RGB565;
    case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS:return true;
    case RETRO_ENVIRONMENT_SHUTDOWN:quit=1;return true;
    default:return false;
    }
}
static void poll_input(void){}
static int16_t input(unsigned port,unsigned dev,unsigned index,unsigned id){
    if(port||dev!=RETRO_DEVICE_JOYPAD||index)return 0;
    if(id==RETRO_DEVICE_ID_JOYPAD_MASK)return (int16_t)(keys|pressed);
    return id<16 && ((keys|pressed)&(1u<<id));
}
#include "audio_queue31.h"
#include "pacing34.h"
static int lcd=-1;
static uint16_t packed[256*240];
static unsigned direct,discarded,duplicates;
static uint16_t lastImage[256*240];
static int64_t lastSent;
static void connect_lcd(void){
    const struct sockaddr_un addr={.sun_family=AF_UNIX,.sun_path="/run/z50-control/snes27"};
    lcd=socket(AF_UNIX,SOCK_DGRAM|SOCK_CLOEXEC|SOCK_NONBLOCK,0);
    if(lcd>=0 && connect(lcd,(const struct sockaddr*)&addr,sizeof(addr))<0){close(lcd);lcd=-1;}
}
static void video(const void *src,unsigned width,unsigned height,size_t pitch){
    if(!src||!width||!height||pitch<2*width||width>512||height>512)return;
    const unsigned lines=height>240?height/2:height;
    int top=(240-(int)lines)/2;
    if(top<0)return;
    if(lcd>=0 && w==720 && h==480){
        const void *buf=src;
        if(width!=256 || height!=240 || pitch!=512){
            if(lines<240){memset(packed,0,top*512);memset(packed+(top+lines)*256,0,(240-lines-top)*512);}
            for(unsigned y=0;y<lines;y++){
                const uint16_t *row=(const void*)((const char*)src+y*(height>240?2:1)*pitch);
                uint16_t *dst=packed+256*(top+y);
                if(width==256)memcpy(dst,row,512);
                else for(unsigned x=0;x<256;x++)dst[x]=row[(x*width)>>8];
            }
            buf=packed;
        }
        /* The LCD retains an unchanged frame. A periodic refresh is required
         * before the display owner's 500 ms timeout, including a paused scene. */
        int64_t t=now_us();
        if(lastSent && t-lastSent<160000 && !pressed && !memcmp(lastImage,buf,sizeof(packed))){
            duplicates++;return;
        }
        if(send(lcd,buf,sizeof(packed),MSG_DONTWAIT|MSG_NOSIGNAL)==sizeof(packed)){
            memcpy(lastImage,buf,sizeof(packed));lastSent=t;direct++;rendered++;return;
        }
        if(errno==EAGAIN||errno==ENOBUFS||errno==EINTR){discarded++;return;}
        close(lcd);lcd=-1;
    }
    for(unsigned y=0;y<240;y++){
        uint32_t *dst=(uint32_t*)(image->data+y*image->bytes_per_line);
        if(y<(unsigned)top||y>=top+lines){memset(dst,0,1024);continue;}
        const uint16_t *row=(const uint16_t*)((const char*)src+(y-top)*(height>240?2:1)*pitch);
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
    static const unsigned char code[]={52,38,23,36,111,116,113,114,53,39,24,25};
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
    window=XCreateSimpleWindow(display,DefaultRootWindow(display),160,80,400,300,0,0,0);
    XSelectInput(display,window,KeyPressMask|KeyReleaseMask|StructureNotifyMask|FocusChangeMask);
    XStoreName(display,window,"Z50 SNES");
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
    char save[64];snprintf(save,sizeof(save),"snes-%016llx.srm",(unsigned long long)id);
    retro_set_environment(environment);retro_set_video_refresh(video);
    retro_set_audio_sample(audio);retro_set_audio_sample_batch(samples27);
    retro_set_input_poll(poll_input);retro_set_input_state(input);retro_init();
    struct retro_game_info info={.path=argv[1],.data=rom,.size=bytes};
    if(!retro_load_game(&info)||!setup())return 5;
    size_t size=retro_get_memory_size(RETRO_MEMORY_SAVE_RAM);
    void *ram=retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);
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
    connect_lcd();
    struct retro_system_av_info av={0};
    retro_get_system_av_info(&av);
    if(av.timing.sample_rate!=16020.0)return 9;
    if(!open27(16020))mark("snes.pcm-off");
    else fprintf(stderr,"SNES 33B2 mix=%u queue=%u\n",(unsigned)av.timing.sample_rate,CAP31);
    signal(SIGTERM,stop_core);signal(SIGINT,stop_core);
    int period=retro_get_region()==RETRO_REGION_PAL?19997:16639;
    int64_t next=now_us(),start=next;
    unsigned frames=0,skips=0,late=0;
    int64_t lastVideo=next-2*period;
    mark("snes.start");
    int audioPaused=0;int64_t longest=0,lastShown=0,worstCore=0;unsigned edges=0;
    while(!quit){
        events();if(quit)break;
        if(paused && !audioPaused && pcm27.dev){
            queue31.head=queue31.used=queue31.ticks=0;
            pcm27.drop(pcm27.dev);
            if(pcm27.prepare(pcm27.dev)<0)close27();
        }
        audioPaused=paused;
        if(paused){usleep(25000);next=start=now_us();frames=rendered=0;lastSent=lastShown=0;lastVideo=next-2*period;skips=0;continue;}
        int64_t diff=next-now_us();
        if(diff>0){usleep((unsigned)diff);events();if(quit||paused)continue;}
        int64_t lag=now_us()-next;
        // Never let statistics reset the game clock. Allow a normal render
        // after a single late tick. Recover without a burst of catch-up frames.
        if(lag>=period)late++;
        // Under load, skip work on a late tick, not an extra full pair.
        int64_t elapsed=now_us()-lastVideo;
        want_video=show34(lag,elapsed,period,skips,pressed);
        if(pressed)edges++;
        if(want_video){skips=0;lastVideo=now_us();}else skips++;
        if(queue31.used)flush31();
        int64_t before=now_us();unsigned oldRendered=rendered;
        retro_run();pressed=0;frames++;next+=period;
        int64_t now=now_us();
        if(now-before>worstCore)worstCore=now-before;
        if(rendered!=oldRendered){
            if(lastShown && now-lastShown>longest)longest=now-lastShown;
            lastShown=now;
        }
        /* Bound the debt but never hide the next recovery tick by resetting lag. */
        if(now-next>2*period)next=now-period;
        if(now-start>=5000000){
            fprintf(stderr,"SNES ms=%ld frames=%u displayed=%u target=%d direct=%u busy=%u late=%u\n",(long)((now-start)/1000),frames,rendered,period==19997?50:60,direct,discarded,late);
            fprintf(stderr,"SNES timing core_max_us=%ld gap_us=%ld presses=%u same=%u\n",(long)worstCore,(long)longest,edges,duplicates);
            worstCore=longest=0;edges=duplicates=0;
            if(pcm27.dev){
                fprintf(stderr,"SNES PCM queued=%u dropped=%u\n",queue31.used,queue31.dropped);
                queue31.dropped=0;
            }
            frames=rendered=direct=discarded=late=0;start=now;
        }
    }
    int rc=0;
    if(size && memcmp(original,ram,size)){
        char tmp[]="snes-save-XXXXXX";
        fd=mkstemp(tmp);
        if(fd<0||write(fd,ram,size)!=(ssize_t)size||fsync(fd)||close(fd)||rename(tmp,save))rc=8;
        if(rc && fd>=0)unlink(tmp);
    }
    close27();
    if(lcd>=0)close(lcd);
    retro_unload_game();retro_deinit();XCloseDisplay(display);
    return rc;
}
