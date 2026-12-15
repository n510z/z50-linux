/* ARMv7 Z50 bounded speaker check, no SoC clock writes. */
typedef unsigned U;
typedef volatile U *Page;
static inline U sc(U nr,U a,U b,U c,U d,U e,U f){
    register U r0 asm("r0")=a,r1 asm("r1")=b,r2 asm("r2")=c,
               r3 asm("r3")=d,r4 asm("r4")=e,r5 asm("r5")=f,r7 asm("r7")=nr;
    asm volatile("svc 0":"+r"(r0):"r"(r1),"r"(r2),"r"(r3),"r"(r4),"r"(r5),"r"(r7):"memory","cc");
    return r0;
}
static inline void barrier(void){asm volatile("dsb sy":::"memory");}
static inline void delay(void){for(volatile U i=0;i<1200;i++)asm volatile("nop");}
static inline void put(Page p,U offset,U v){p[offset/4]=v;barrier();}
static inline U get(Page p,U offset){U val=p[offset/4];barrier();return val;}
static int idle(Page p){return (get(p,20)&0x134)==0x24 && get(p,32)==0 && get(p,60)==0;}
static int pins(Page g){
    return (get(g,20)&1) && !(get(g,0x214)&1) && (get(g,0x114)&1) &&
        (get(g,0x128)&0x1c0)==0x140 && (get(g,0x228)&0x140)==0x140;
}
/* Configuration order observed in the isolated S70R setup. */
static const U offsets[]={12,16,8,56,24,28,52,76};
static const U reset[]={33,0x1f00,0,0,0,0,0x800000,8};
static const U setup[]={39,0xf00,9,0,0,0,0x1fe0,0x808};
static int matches(Page s,const U *vals){
    for(U i=0;i<8;i++)if(get(s,offsets[i])!=vals[i])return 0;
    return 1;
}
static void program(Page s,const U *vals){
    for(U i=0;i<8;i++)put(s,offsets[i],vals[i]);
}
/* Retain samples in RAM until CS and SIO have been restored. */
static U trace[16][9],count,low;
static int xfer(Page s,U out,U *in){
    U *t=trace[count++];
    t[0]=out;t[1]=get(s,20);
    if(!idle(s))return 0;
    int ok=0;
    put(s,60,1);
    t[2]=get(s,60);t[3]=get(s,20);
    for(U j=0;j<16384;j++){
        U sr=get(s,20);t[4]=sr;
        if(sr&0x100)break;
        if((sr&0x34)!=0x24)continue;
        put(s,0,out);
        for(U i=0;i<16384;i++){
            U status=get(s,20);t[5]=status;
            if(status&0x100)break;
            if(!(status&0x20)){*in=get(s,4)&65535;t[6]=*in;ok=1;break;}
        }
        break;
    }
    put(s,60,0);
    for(U i=0;i<16384;i++)if((get(s,60)&1)==0)break;
    t[7]=get(s,60);t[8]=get(s,20);
    return ok && idle(s);
}
/* S70R 10117c56 sends two consecutive words under one SIO enable. */
static int pair(Page s,U reg,U val){
    if(!idle(s))return 0;
    U *t=trace[count++],*v=trace[count++];
    t[0]=reg;v[0]=val;t[1]=get(s,20);
    int ok=0;
    put(s,60,1);
    t[2]=get(s,60);t[3]=get(s,20);
    for(U j=0;j<16384;j++){
        U sr=get(s,20);t[4]=sr;
        if(sr&0x100)break;
        if((sr&0x34)!=0x24)continue;
        /* Empty 16-word FIFO. */
        put(s,0,reg);put(s,0,val);
        for(U n=0;n<2;n++){
            U *row=n?v:t;
            for(U i=0;i<16384;i++){
                U status=get(s,20);row[5]=status;
                if(status&0x100)break;
                if(!(status&0x20)){row[6]=get(s,4)&65535;ok++;break;}
            }
            if(ok!=(int)n+1)break;
        }
        break;
    }
    put(s,60,0);
    for(U i=0;i<16384;i++)if(!(get(s,60)&1))break;
    v[7]=get(s,60);v[8]=get(s,20);
    return ok==2 && idle(s);
}
static void dump(U *src,U n){
    static char line[100];
    U k=0;
    for(U i=0;i<n;i++){
        for(int j=28;j>=0;j-=4)line[k++]="0123456789abcdef"[(src[i]>>j)&15];
        line[k++]=(i+1==n)?'\n':' ';
    }
    sc(4,1,(U)line,k,0,0,0);
}
/* One finite test. Access only SIO6 and its existing CS. The host cannot
 * supply registers, levels, duration or a second run via arguments. */
static Page G,S;
static U first[256],error[4],enabled[4],done,dirty[256],diff[4],temps[5];
static const U regs[]={0x6e,0x31,0x28,0x29,0x1a,0x33,0x30,0x17,0x19,8,0x9b,0x9c,0x9f,0x1c};
#define N (sizeof(regs)/sizeof(regs[0]))
static int waitms(U n){
    U t[2]={0,n*1000000u};
    return sc(162,(U)t,0,0,0,0,0)==0;
}
static int io(U reg,U data,U *dest){
    if(!pins(G)||!matches(S,setup)||!idle(S))return 0;
    count=0;
    put(G,20,65536);delay();
    U v=0;
    int ok=!(get(G,20)&1);
    if(ok)ok=dest?(xfer(S,0x8000|reg,&v)&&xfer(S,0,dest)):pair(S,reg,data);
    delay();put(G,20,65537);delay();
    return ok && pins(G);
}
static U readreg(U reg){
    U v=0;
    return io(reg,0,&v)?v:0x10000;
}
static U mask(U k){
    if(k==0x28||k==0x29)return 0xff;
    if(k==0x30)return 6;
    if(k==0x31)return 0xd3;
    return 65535;
}
static int apply(U k,U v){
    dirty[k]=1;
    U seen=0x10000;
    if(io(k,v,0))seen=readreg(k);
    if(seen<=65535 && ((seen^v)&mask(k))==0)return 1;
    if(!error[0]){error[0]=k;error[1]=v;error[2]=seen;}
    return 0;
}
static void silence(U k,U v){
    for(U retry=0;retry<3;retry++)if(apply(k,v))return;
    error[3]=k;
}
static int restore(void){
    if(dirty[0x6e])silence(0x6e,first[0x6e]);
    if(dirty[0x31])silence(0x31,0xd3);
    if(dirty[0x28])silence(0x28,0x100);
    if(dirty[0x31]){waitms(8);silence(0x31,first[0x31]);waitms(5);}
    if(dirty[0x1a])silence(0x1a,first[0x1a]);
    for(U i=0;i<N;i++){
        U k=regs[i];
        if(dirty[k] && k!=0x28 && k!=0x31 && k!=0x6e && k!=0x1a){
            if(k==8||k==0x1c)waitms(5);
            silence(k,first[k]);
        }
    }
    for(U i=0;i<N;i++){
        U k=regs[i],v=readreg(k);
        if(v>65535||((first[k]^v)&mask(k))){
            ++diff[0];diff[1]=k;diff[2]=first[k];diff[3]=v;
        }
    }
    return !diff[0] && !error[3] && readreg(15)==0x6243;
}
static U tones(void){
    if(readreg(15)!=0x6243 || readreg(15)!=0x6243)return 7;
    for(U i=0;i<N;i++){
        U k=regs[i];first[k]=readreg(k);
        if(first[k]>65535)return 6;
    }
    if(!(first[0x17]&0x100)||!(first[0x30]&2)||first[0x31]!=16 || first[0x6e]!=2 || first[8]!=0x9c4 ||
       first[0x19]||first[0x1a]||first[0x1c]||first[0x28]||first[0x29]||
       (first[0x9b]&3)||first[0x33]!=3 ||readreg(5)!=24 ||readreg(0x69) ||
       readreg(0x1b)!=16 || (readreg(0x38)&0x11fff)!=0x0506 || readreg(0x2f)&3)return 5;
#define SET(k,v) do{if(!apply(k,v))return 4;}while(0)
    /* WM8962 rev 4.4 tables 112 and 67. Free-running oscillator only,
       ~12 MHz, 256 fs. The DAC stays muted for external PCM data. */
    /* Follow the order in Nikon table 0. Bias is applied before the FLL.
       Allow the analogue supply to settle before checking its status. */
    dirty[0x1c]=1;
    if(!io(0x1c,0x18,0))return 4;
    SET(0x19,0x1c0);
    if(!waitms(60))return 3;
    U bias=readreg(0x1c);
    if(bias!=0x18){error[0]=0x1c;error[1]=0x18;error[2]=bias;return 4;}
    SET(0x9b,first[0x9b]|2);
    SET(0x9c,(first[0x9c]&~0x1f8u)|0x38);
    SET(0x9f,(first[0x9f]&~0x7fu)|0x33);
    if(!waitms(5))return 3;
    SET(8,0xbc4);SET(8,0xbe4);
    /* Both thermal protections are already active. Leave them as found. */
    SET(0x33,0x42);
    SET(0x1a,0x190);
    SET(0x28,0x100);
    if(!waitms(15))return 3;
    temps[0]=readreg(0x2f);
    if(temps[0]&0x10003)return 2;
    SET(0x31,0xd3);
    if(!waitms(25))return 3;
    SET(0x28,0x16f);
    SET(0x31,0xc4);
    /* Hold the output continuously for 1 s before and 0.6 s after.
       Same gain for all tones, one step below Nikon table 7. */
    if(!waitms(500)||!waitms(500))return 3;
    for(U i=0;i<4;i++){
        if(i && !waitms(i==1?550:230))return 3;
        temps[i+1]=readreg(0x2f);
        if((temps[i+1]&0x10003)||readreg(15)!=0x6243||
            (readreg(0x28)&0x100ff)!=0x6f)return 2;
        SET(0x6e,i?0xe5:0xe3);
        enabled[i]=readreg(0x6e);
        if(enabled[i]!=(i?0xe5u:0xe3u))return 3;
        for(U t=0;t<(i?1u:5u);t++){
            if(!waitms(170))return 3;
            if((readreg(0x2f)&0x10003) || readreg(0x6e)!=enabled[i])return 2;
        }
        SET(0x6e,2);
        done++;
    }
    if(!waitms(600))return 3;
    return 0;
}
__attribute__((noreturn)) void _start(void){
    U code=1,restored=0;
    U fd=sc(5,(U)"/dev/mem",0x101002,0,0,0,0);
    if(fd<0xfffff001){
        U g=sc(192,0,4096,3,1,fd,0x4282);
        U s=sc(192,0,4096,3,1,fd,0x2c0a0);
        if(g && s && g<0xfffff000 && s<0xfffff000){
            G=(Page)g;S=(Page)(s+0x600);
            if(pins(G) && idle(S) && (get(S,72)&511)==16 && !get(S,96) && matches(S,reset)){
                program(S,setup);
                code=tones();
                if(dirty[0x1c]){restored=restore();if(!restored)code=8;}
                if(get(S,60)==0)program(S,reset);
                if(!matches(S,reset)||!pins(G)||!idle(S))code=9;
            }
        }
    }
    U result[]={code,done,restored,enabled[0],enabled[1],enabled[2],enabled[3]};
    dump(result,7);dump(error,4);dump(diff,4);dump(temps,5);
    for(U i=0;i<N;i++){U row[]={regs[i],first[regs[i]]};dump(row,2);}
    sc(1,code,0,0,0,0,0);__builtin_unreachable();
}
