/* ARMv7 Z50 restore only R28, no tone, no SoC clock writes. */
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
static U first[256],error[4],enabled[2],done,dirty[256],diff[4],temps[3];
static const U regs[]={0x6e,0x31,0x28,0x29,0x1a,0x33,0x30,0x17,0x19,0x1c,8,0x9b,0x9c,0x9f};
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
static U tones(void){
    if(readreg(15)!=0x6243 || readreg(15)!=0x6243)return 7;
    if(readreg(0x31)!=16 || readreg(0x6e)!=2 || readreg(8)!=0x9c4 ||
       readreg(0x19)||readreg(0x1a)||readreg(0x28)||readreg(0x29))return 5;
    first[0x1c]=readreg(0x1c);
    if(first[0x1c]==0)return 0;
    if(first[0x1c]!=0x18)return 5;
    if(!io(0x1c,0,0))return 4;
    waitms(20);
    enabled[0]=readreg(0x1c);
    return enabled[0] || readreg(15)!=0x6243 ? 8:0;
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
                restored=(code==0);
                if(get(S,60)==0)program(S,reset);
                if(!matches(S,reset)||!pins(G)||!idle(S))code=9;
            }
        }
    }
    U result[]={code,done,restored,enabled[0],enabled[1]};
    dump(result,5);dump(error,4);dump(diff,4);dump(temps,3);
    for(U i=0;i<N;i++){U row[]={regs[i],first[regs[i]]};dump(row,2);}
    sc(1,code,0,0,0,0,0);__builtin_unreachable();
}
