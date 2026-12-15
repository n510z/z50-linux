/* Prefer ALSA. Without it connect to the Z50 playback service on demand. */
#include <dlfcn.h>
#define PLAYBACK_NODE "/dev/snd/pcmC0D0p"
#define Z50_PCM31 "/run/z50-control/pcm31"
static inline int canPlay31(void){
    return !access(PLAYBACK_NODE,W_OK)||!access(Z50_PCM31,W_OK);
}
#define VOLUME_FILE "/home/desktop/.z50-volume"
static inline unsigned volume27(void){
    unsigned char v=25;
    int f=open(VOLUME_FILE,O_RDONLY|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK);
    if(f>=0){if(read(f,&v,1)!=1||v>100)v=25;close(f);}
    return v;
}
#ifndef PREFS_ONLY
#include <sys/socket.h>
#include <sys/un.h>
#include "resample31.h"
static struct {
    void *lib,*dev;
    int (*open)(void **,const char *,int,int);
    int (*params)(void *,int,int,unsigned,unsigned,int,unsigned);
    long (*write)(void *,const void *,unsigned long);
    int (*prepare)(void *),(*close)(void *),(*drop)(void *);
    int fd;
    struct rate31 r;
    unsigned volume;
} pcm27;
/* The unprivileged frontend sends mono samples only. There is no register,
 * volume-control or filename protocol on the privileged side. */
static int disconnect31(void *p){
    (void)p;
    if(pcm27.fd>=0)close(pcm27.fd);
    pcm27.fd=-1;pcm27.r.phase=0;pcm27.r.sum=0;
    return 0;
}
static int reset31(void *p){return disconnect31(p);}
static long deliver31(void *p,const void *in,unsigned long count){
    (void)p;
    if(pcm27.fd<0){
        const struct sockaddr_un sa={.sun_family=AF_UNIX,.sun_path=Z50_PCM31};
        int fd=socket(AF_UNIX,SOCK_SEQPACKET|SOCK_CLOEXEC|SOCK_NONBLOCK,0);
        if(fd<0)return -ENODEV;
        int limit=4096;
        if(setsockopt(fd,SOL_SOCKET,SO_SNDBUF,&limit,sizeof(limit)) ||
           connect(fd,(const struct sockaddr*)&sa,sizeof(sa))){
            int e=errno;close(fd);return -e;
        }
        pcm27.fd=fd;
    }
    int16_t samples[512];
    struct rate31 next=pcm27.r;
    unsigned n=mono31(&next,in,(unsigned)count,samples);
    if(n){
        ssize_t bytes=send(pcm27.fd,samples,n*2,MSG_NOSIGNAL|MSG_DONTWAIT);
        if(bytes<0)return errno==EPIPE?-ENODEV:-errno;
        if(bytes!=n*2)return -EIO;
    }
    pcm27.r=next;
    return (long)count;
}
static void close27(void){
    if(pcm27.dev){pcm27.drop(pcm27.dev);pcm27.close(pcm27.dev);}
    if(pcm27.lib)dlclose(pcm27.lib);
    memset(&pcm27,0,sizeof(pcm27));
}
static int open27(unsigned rate){
    unsigned volume=volume27();
    if(!volume)return 0;
    if(access(PLAYBACK_NODE,W_OK)){
        if((rate!=32040 && rate!=48000)||access(Z50_PCM31,W_OK))return 0;
        pcm27.dev=&pcm27;
        pcm27.r.rate=rate;pcm27.fd=-1;
        pcm27.write=deliver31;
        pcm27.prepare=reset31;pcm27.drop=disconnect31;pcm27.close=disconnect31;
        pcm27.volume=volume;
        mark("pcm.speaker31");
        return 1;
    }
    pcm27.lib=dlopen("libasound.so.2",RTLD_NOW|RTLD_LOCAL);
    if(!pcm27.lib)return 0;
#define PCM_FN(key,name) if(!(pcm27.key=dlsym(pcm27.lib,"snd_pcm_" #name)))goto fail
    PCM_FN(open,open);
    PCM_FN(params,set_params);
    PCM_FN(write,writei);
    PCM_FN(drop,drop);
    PCM_FN(prepare,prepare);
    PCM_FN(close,close);
#undef PCM_FN
    void *dev=NULL;
    if(pcm27.open(&dev,"plughw:0,0",0,1)<0)goto fail;
    pcm27.dev=dev;
    /* S16_LE, RW_INTERLEAVED, stereo, allow conversion by plughw. */
    if(pcm27.params(dev,2,3,2,rate,1,80000)<0)goto fail;
    pcm27.volume=volume;
    mark("pcm.ready");
    return 1;
fail:
    close27();
    return 0;
}
static size_t write27(const int16_t *src,size_t frames){
    if(!pcm27.dev||!frames)return 0;
    int16_t scaled[2048];
    if(frames>1024)frames=1024;
    int gain=(int)pcm27.volume;
    for(size_t i=0;i<2*frames;i++)scaled[i]=(int16_t)((int)src[i]*gain/100);
    long n=pcm27.write(pcm27.dev,scaled,frames);
    if(n==-EPIPE){pcm27.prepare(pcm27.dev);return 0;}
    if(n==-EAGAIN||n==-EINTR)return 0;
    if(n<0){close27();return 0;}
    return (size_t)n;
}
#endif
