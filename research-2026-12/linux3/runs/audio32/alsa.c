/* Diagnostic adapter for the pre-existing v29 binary in an isolated guest. */
static void mark(const char *s){fprintf(stderr,"probe %s\n",s);}
static int route(const char *s,int mode){return strstr(s,"/dev/snd/")?-1:access(s,mode);}
#define access route
#include "pcm27.h"
int snd_pcm_open(void **d,const char *s,int mode,int nonblock){*d=&pcm27;return 0;}
int snd_pcm_set_params(void*d,int fmt,int access_mode,unsigned ch,unsigned rate,int cv,unsigned us){
    return ch==2 && fmt==2 && open27(rate)?0:-1;
}
long snd_pcm_writei(void*d,const void*buf,unsigned long n){
    size_t r=write27(buf,n);return r?(long)r:-11;
}
int snd_pcm_prepare(void*d){return reset31(d);}
int snd_pcm_drop(void*d){return disconnect31(d);}
int snd_pcm_close(void*d){close27();return 0;}
