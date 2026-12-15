/* Nikon QuickTime PCM only. Video is independent, including on parser errors. */
#include "pcm27.h"
typedef struct { const unsigned char *p; size_t n; } atom27;
static unsigned be27(const unsigned char *p){
    return (unsigned)p[0]<<24|(unsigned)p[1]<<16|(unsigned)p[2]<<8|p[3];
}
static uint64_t wide27(const unsigned char *p){return (uint64_t)be27(p)<<32|be27(p+4);}
static atom27 next27(atom27 *a,const char *tag){
    while(a->n>=8){
        const unsigned char *p=a->p;
        unsigned n=be27(p);
        if(n<8||n>a->n)break;
        a->p+=n;a->n-=n;
        if(!memcmp(p+4,tag,4))return (atom27){p+8,n-8};
    }
    return (atom27){0};
}
static atom27 child27(atom27 a,const char *name){return next27(&a,name);}
typedef struct {uint64_t offset,first;unsigned frames;} chunk27;
static struct {
    int fd;
    chunk27 *chunks;
    unsigned count,index;
    int64_t cursor,limit;
} track27={.fd=-1};
static int parse27(atom27 moov,uint64_t size){
    atom27 tr;
    while((tr=next27(&moov,"trak")).p){
        atom27 md=child27(tr,"mdia"),hd=child27(md,"hdlr");
        if(hd.n<12||memcmp(hd.p+8,"soun",4))continue;
        atom27 st=child27(child27(md,"minf"),"stbl"),desc=child27(st,"stsd");
        if(desc.n<44||be27(desc.p+4)!=1||be27(desc.p+8)<36||
           memcmp(desc.p+12,"sowt",4)||be27(desc.p+32)!=0x00020010||be27(desc.p+40)!=48000u<<16)continue;
        atom27 sizes=child27(st,"stsz"),map=child27(st,"stsc"),offsets=child27(st,"stco");
        unsigned step=4;
        if(!offsets.p){offsets=child27(st,"co64");step=8;}
        if(sizes.n<12||be27(sizes.p+4)!=4||map.n<20||offsets.n<8)continue;
        unsigned n=be27(offsets.p+4),runs=be27(map.p+4);
        if(!n||n>65536||n>(offsets.n-8)/step||!runs||runs>n||runs>(map.n-8)/12||be27(map.p+8)!=1)continue;
        chunk27 *chunks=calloc(n,sizeof(*chunks));
        if(!chunks)return 0;
        unsigned j=0,i=0;
        uint64_t first=0;
        for(;i<n;i++){
            if(j+1<runs&&be27(map.p+8+12*(j+1))==i+1)j++;
            const unsigned char *a=offsets.p+8+i*step;
            uint64_t off=step==4?be27(a):wide27(a);
            unsigned frames=be27(map.p+12+j*12);
            if(!frames||frames>480000||be27(map.p+16+j*12)!=1||off>size||4ULL*frames>size-off)break;
            chunks[i]=(chunk27){off,first,frames};first+=frames;
        }
        if(i!=n||j+1!=runs||first!=be27(sizes.p+8)){free(chunks);continue;}
        track27.chunks=chunks;track27.count=n;return 1;
    }
    return 0;
}
static void stopTrack27(void){
    close27();
    if(track27.fd>=0)close(track27.fd);
    free(track27.chunks);
    memset(&track27,0,sizeof(track27));track27.fd=-1;
}
static void startTrack27(const char *path){
    if(!canPlay31())return;
    int f=open(path,O_RDONLY|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK);
    if(f<0)return;
    struct stat st;
    if(fstat(f,&st)||!S_ISREG(st.st_mode)||st.st_size<16){close(f);return;}
    uint64_t at=0,end=st.st_size;
    unsigned char h[16];
    for(unsigned i=0;i<1024&&end-at>=16;i++){
        if(pread(f,h,16,at)!=16)break;
        uint64_t n=be27(h),prefix=8;
        if(n==1){n=wide27(h+8);prefix=16;}
        if(n<prefix||n>end-at)break;
        if(!memcmp(h+4,"moov",4)){
            if(n>16u<<20)break;
            size_t bytes=n-prefix;
            unsigned char *buf=malloc(bytes);
            if(!buf)break;
            int ok=pread(f,buf,bytes,at+prefix)==(ssize_t)bytes&&parse27((atom27){buf,bytes},end);
            free(buf);
            track27.fd=f;
            if(!ok||!open27(48000))stopTrack27();
            return;
        }
        at+=n;
    }
    close(f);
}
static void syncTrack27(int ms){
    if(!pcm27.dev||ms<0)return;
    int64_t target=48LL*ms;
    if(!track27.limit||track27.cursor<target-4800||track27.cursor>target+7200){
        track27.cursor=target;track27.index=0;
        /* POS is sparse (every six video frames). A late POS during the
           initial codec lock must not tear down the very same stream.
           Intentional seek and pause close it in media.c. */
        if(track27.limit && pcm27.lib){pcm27.drop(pcm27.dev);pcm27.prepare(pcm27.dev);}
    }
    /* Stop feeding if frame notifications stall. */
    track27.limit=target+16800;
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
