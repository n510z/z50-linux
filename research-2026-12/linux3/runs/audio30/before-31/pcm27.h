/* Optional unprivileged ALSA client. The camera kernel must first provide
 * a real playback PCM. Never ask the desktop to start a sound daemon. */
#include <dlfcn.h>
#define PLAYBACK_NODE "/dev/snd/pcmC0D0p"
#define VOLUME_FILE "/home/desktop/.z50-volume"
static inline unsigned volume27(void){
    unsigned char v=25;
    int f=open(VOLUME_FILE,O_RDONLY|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK);
    if(f>=0){if(read(f,&v,1)!=1||v>100)v=25;close(f);}
    return v;
}
#ifndef PREFS_ONLY
static struct {
    void *lib,*dev;
    int (*open)(void **,const char *,int,int);
    int (*params)(void *,int,int,unsigned,unsigned,int,unsigned);
    long (*write)(void *,const void *,unsigned long);
    int (*prepare)(void *),(*close)(void *),(*drop)(void *);
    unsigned volume;
} pcm27;
static void close27(void){
    if(pcm27.dev){pcm27.drop(pcm27.dev);pcm27.close(pcm27.dev);}
    if(pcm27.lib)dlclose(pcm27.lib);
    memset(&pcm27,0,sizeof(pcm27));
}
static int open27(unsigned rate){
    if(access(PLAYBACK_NODE,W_OK))return 0;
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
    pcm27.volume=volume27();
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
