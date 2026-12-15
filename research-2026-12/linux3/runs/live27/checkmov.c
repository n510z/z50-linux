
typedef unsigned long long size_t,uint64_t;
typedef long long int64_t;
#define NULL ((void*)0)
static unsigned long long pool[1024];
static void *allocate(size_t n,size_t s){return n*s<=sizeof(pool)?pool:NULL;}
#define calloc allocate
#define free(p) (void)(p)
static int cmp(const unsigned char *a,const void *v,int n){
 const unsigned char *b=v;for(int i=0;i<n;i++)if(a[i]!=b[i])return 1;return 0;
}
#define memcmp cmp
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

__declspec(dllexport) int run(const unsigned char *p,size_t n){
 if(!parse27((atom27){p,n},0x200000000ULL))return 0;
 return track27.count==2&&track27.chunks[1].first==50&&track27.chunks[1].frames==25&&track27.chunks[1].offset==12345?1:2;
}
