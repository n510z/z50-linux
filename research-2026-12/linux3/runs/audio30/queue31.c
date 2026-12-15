
typedef unsigned size_t;
typedef short int16_t;
typedef int ssize_t;
typedef long long int64_t;
typedef unsigned long long uint64_t;
static struct {int dev;} pcm27={1};
static int16_t output[24000],input[24000];
static unsigned cap,used,reads,fail,stopped;
void *memcpy(void *out,const void *in,unsigned n){
    for(unsigned i=0;i<n;i++)((char*)out)[i]=((const char*)in)[i];
    return out;
}
static size_t write27(const int16_t *data,unsigned frames){
    if(fail){pcm27.dev=0;return 0;}
    if(frames>cap)frames=cap;
    if(used+frames>12000)return 0;
    memcpy(output+2*used,data,4*frames);used+=frames;return frames;
}
#include "../../../linux4/tools/retro1/snes/audio_queue31.h"
#include "../../../linux4/userspace/quick/resample31.h"
typedef struct {uint64_t offset,first;unsigned frames;} chunk27;
static struct {int fd;chunk27 *chunks;unsigned count,index;int64_t cursor,limit;} track27;
static void stopTrack27(void){pcm27.dev=0;stopped++;}
static int pread(int fd,void *out,unsigned n,uint64_t off){
    reads++;
    if(off+n>sizeof(input))return -1;
    memcpy(out,(char*)input+(unsigned)off,n);return n;
}
static void pumpTrack27(void){
    /* Bound catch-up work to 50 ms of PCM and eight card reads per pass.
       Short MOV chunks must not each cost one 12 ms UI poll. */
    unsigned budget=2400;
    for(unsigned pass=0;pass<8 && budget && pcm27.dev && track27.cursor<track27.limit;pass++){
        uint64_t pos=track27.cursor;
        while(track27.index<track27.count){
            chunk27 c=track27.chunks[track27.index];
            if(pos<c.first+c.frames)break;
            track27.index++;
        }
        if(track27.index==track27.count)return;
        chunk27 c=track27.chunks[track27.index];
        if(pos<c.first){stopTrack27();return;}
        unsigned n=c.frames-(pos-c.first);
        if(n>960)n=960;
        if(n>budget)n=budget;
        if(track27.limit-track27.cursor<n)n=(unsigned)(track27.limit-track27.cursor);
        int16_t samples[1920];
        if(pread(track27.fd,samples,n*4,c.offset+(pos-c.first)*4)!=(ssize_t)(n*4)){stopTrack27();return;}
        size_t sent=write27(samples,n);
        if(!pcm27.dev||sent>n)break;
        track27.cursor+=sent;
        budget-=(unsigned)sent;
        if(sent<n)return;
    }
    /* Keep the last samples queued until the video clock reaches EOF. */
    if(!pcm27.dev)stopTrack27();
}

static chunk27 chunks[100];
static unsigned test(void){
    for(int i=0;i<12000;i++){input[2*i]=i;input[2*i+1]=-i;}
    cap=0;
    if(samples27(input,640)!=640||used||queue31.used!=640)return 1;
    cap=211;samples27(input+1280,640);
    if(used!=422||queue31.used!=858)return 2;
    cap=1024;flush31();
    for(unsigned i=1280;i<10880;i+=640)samples27(input+2*i,640);
    for(unsigned i=10880;i<11080;i++)audio(i,-(int)i);
    flush31();
    if(used!=11080||queue31.used||queue31.dropped)return 3;
    for(unsigned i=0;i<2*used;i++)if(input[i]!=output[i])return 4;
    used=0;cap=0;samples27(input,3000);samples27(input+6000,600);
    if(queue31.used!=2560||queue31.dropped!=1040)return 5;
    cap=1024;flush31();flush31();
    if(used!=2560||queue31.used)return 6;
    for(unsigned i=0;i<2*used;i++)if(input[2080+i]!=output[i])return 7;
    fail=1;samples27(input,640);
    if(pcm27.dev||queue31.used)return 8;
    fail=used=0;pcm27.dev=1;
    for(unsigned i=0;i<100;i++)chunks[i]=(chunk27){400*i,100*i,100};
    track27.chunks=chunks;track27.count=100;track27.limit=9201;
    cap=0;pumpTrack27();if(used||track27.cursor||reads!=1)return 9;
    cap=1024;reads=0;pumpTrack27();if(used!=800||reads!=8)return 10;
    cap=31;pumpTrack27();if(used!=831||track27.cursor!=831)return 11;
    cap=1024;for(int i=0;i<15;i++)pumpTrack27();
    if(used!=9201||track27.cursor!=9201||stopped)return 12;
    for(unsigned i=0;i<2*used;i++)if(input[i]!=output[i])return 13;
    track27.limit=15000;pumpTrack27();
    if(used!=10000||stopped)return 14;
    track27.index=0;track27.cursor=0;chunks[0].offset=999999;
    pumpTrack27();if(!stopped||pcm27.dev)return 15;
    for(unsigned k=0;k<2;k++){
        unsigned rate=k?32040:48000,frames=k?8010:12000;
        struct rate31 a={rate,0,0},b=a;
        unsigned expected=mono31(&a,input,frames,output),actual=0;
        if(expected!=4000||a.phase||a.sum)return 16;
        for(unsigned i=0;i<frames;){
            unsigned n=i%900+1;if(n>frames-i)n=frames-i;
            actual+=mono31(&b,input+2*i,n,output+4000+actual);
            i+=n;
        }
        if(actual!=4000||b.phase||b.sum)return 17;
        for(unsigned i=0;i<8000;i++)if(output[i]!=0)return 18;
        for(unsigned i=0;i<2*frames;i++)input[i]=-32768;
        if(mono31(&b,input,frames,output)!=4000)return 19;
        for(unsigned i=0;i<4000;i++)if(output[i]!=-32768)return 20;
        for(int i=0;i<12000;i++){input[2*i]=i;input[2*i+1]=-i;}
    }
    return 0;
}
void _start(void){
    register unsigned res asm("r0")=test();
    asm volatile("svc 0"::"r"(res):"memory");
}
