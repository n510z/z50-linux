// On a wedged codec use libavcodec in a separate unprivileged process.
// Preview uses IDRs. Colour mode sends the original GOPs. No MMIO, networking or external files.
#include <dlfcn.h>
typedef struct {unsigned char *data[8];int stride[8];void *ext;int w,h,samples,format;} VideoFrame;
typedef struct {void *buffer;int64_t pts,dts;unsigned char *data;int size;} Packet;
#define LOAD(name,type,params) type (*name)params=dlsym(lib,#name);if(!name)return 2
enum {PW=720,PH=404};
struct picture {int time,total;unsigned char pixels[PW*PH*4];};
static struct picture pic;
static unsigned char clamp(int x){return x<0?0:x>255?255:x;}
static int frames(int color){
    void *lib=dlopen("libavcodec.so.59",RTLD_NOW);
    if(!lib)return 2;
    LOAD(avcodec_find_decoder_by_name,void *,(const char *));
    LOAD(avcodec_alloc_context3,void *,(void *));
    LOAD(avcodec_open2,int,(void *,void *,void *));
    LOAD(av_opt_set,int,(void *,const char *,const char *,int));
    LOAD(av_packet_alloc,Packet *,(void));
    LOAD(av_frame_alloc,VideoFrame *,(void));
    LOAD(av_new_packet,int,(Packet *,int));
    LOAD(av_packet_unref,void,(Packet *));
    LOAD(avcodec_flush_buffers,void,(void *));
    LOAD(avcodec_send_packet,int,(void *,Packet *));
    LOAD(avcodec_receive_frame,int,(void *,VideoFrame *));
    void *codec=avcodec_find_decoder_by_name("h264");
    if(!codec)return 2;
    void *ctx=avcodec_alloc_context3(codec);
    if(!ctx)return 2;
    if(!color)av_opt_set(ctx,"skip_loop_filter","all",0);
    av_opt_set(ctx,"threads","2",0);
    av_opt_set(ctx,"thread_type",color?"frame":"slice",0);
    av_opt_set(ctx,"max_pixels","8355840",0);
    if(avcodec_open2(ctx,codec,NULL)<0)return 2;
    Packet *pkt=av_packet_alloc();
    VideoFrame *f=av_frame_alloc();
    if(!f||!pkt)return 2;
    int h[3]={0},times[64]={0}; unsigned sent=0,receivedFrames=0;
    for(;;){
        int eof=fread(h,sizeof(h),1,stdin)!=1;
        if(eof&&!color)break;
        if(!eof){
        int n=h[2];
        if(n<1||n>16*1024*1024||av_new_packet(pkt,n)<0||pkt->size!=n)return 3;
        if(fread(pkt->data,1,n,stdin)!=(size_t)n)return 3;
        if(!color)avcodec_flush_buffers(ctx);
        if(sent-receivedFrames>=64)return 4;
        times[sent++%64]=h[0];
        if(avcodec_send_packet(ctx,pkt)<0)return 4;
        av_packet_unref(pkt);
        }
        if(!color||eof)avcodec_send_packet(ctx,NULL);
        while(avcodec_receive_frame(ctx,f)>=0){
        if(receivedFrames==sent)return 5;
        if((f->format!=0&&f->format!=12)||f->w<16||f->h<16||f->w>3840||f->h>2176)return 6;
        pic.time=times[receivedFrames++%64];pic.total=h[1];
        int w=PH*f->w/f->h;
        if(w>PW)w=PW;
        for(int j=0;j<PH;j++){
            int y=j*f->h/PH;
            unsigned char *p=&pic.pixels[(j*PW+(PW-w)/2)*4];
            const unsigned char *l=f->data[0]+y*f->stride[0],*u=f->data[1]+y/2*f->stride[1],*v=f->data[2]+y/2*f->stride[2];
            for(int i=0,x=0,step=(f->w<<16)/w;i<w;i++,x+=step,p+=4){
                int a=l[x>>16],b=u[x>>17]-128,c=v[x>>17]-128;
                p[0]=clamp(a+(454*b>>8));p[1]=clamp(a-((88*b+183*c)>>8));p[2]=clamp(a+(359*c>>8));
            }
        }
        if(fwrite(&pic,1,sizeof(pic),stdout)!=sizeof(pic)||fflush(stdout))return 7;
        }
        if(eof)break;
    }
    return 0;
}
static int pid;
static size_t received;
static Pixmap still;
static void startPreview(void){
    int io[2];char t[32];snprintf(t,sizeof(t),"%d",pos);
    if(pipe2(io,O_CLOEXEC)<0)return;
    pid=fork();
    if(pid==0){
        setpgid(0,0);
        dup2(io[1],1);
        execl("/opt/z50/movie","movie",preview==2?"-color":"-preview","-file",file,"-seek",t,(char*)0);
        _exit(127);
    }
    close(io[1]);
    if(pid<0){pid=0;close(io[0]);return;}
    setpgid(pid,pid);fd=io[0];received=0;
    fcntl(fd,F_SETFL,O_NONBLOCK);
    strcpy(msg,preview==2?"Цвет · программное декодирование…":"Декодер занят · открываю ключевые кадры…");
}
static void stop(void);
static void showPreview(void){
    ssize_t n=read(fd,(char *)&pic+received,sizeof(pic)-received);
    if(n<0&&(errno==EAGAIN||errno==EINTR))return;
    if(n<=0){
        int ok=playing;
        stop();pos=0;
        strcpy(msg,ok?(preview==2?"Конец видео":"Конец предпросмотра"):"Нет кадров. Попробуйте VLC.");return;
    }
    received+=n;
    if(received<sizeof(pic))return;
    received=0;
    XImage *im=XCreateImage(d,DefaultVisual(d,0),DefaultDepth(d,0),ZPixmap,0,(char*)pic.pixels,PW,PH,32,PW*4);
    if(!im)return;
    if(!still)still=XCreatePixmap(d,win,PW,PH,DefaultDepth(d,0));
    XPutImage(d,still,gc,im,0,0,0,0,PW,PH);
    im->data=NULL;XDestroyImage(im);
    pos=pic.time;duration=pic.total;
    if(!playing)mark("preview-frame");
    playing=1;
}
