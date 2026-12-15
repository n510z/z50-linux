/* IF0 bounded silence test. No DMA, SIO, GPIO or codec access. */
typedef unsigned U;
typedef volatile U *Page;
static inline U sc(U nr,U a,U b,U c,U d,U e,U f){
    register U r0 asm("r0")=a,r1 asm("r1")=b,r2 asm("r2")=c,
               r3 asm("r3")=d,r4 asm("r4")=e,r5 asm("r5")=f,r7 asm("r7")=nr;
    asm volatile("svc 0":"+r"(r0):"r"(r1),"r"(r2),"r"(r3),"r"(r4),"r"(r5),"r"(r7):"memory","cc");
    return r0;
}
static inline void barrier(void){asm volatile("dsb sy":::"memory");}
static inline void put(Page p,U offset,U v){p[offset/4]=v;barrier();}
static inline U get(Page p,U offset){U val=p[offset/4];barrier();return val;}
static void dump(U *src,U n){
    static char line[100];
    U k=0;
    for(U i=0;i<n;i++){
        for(int j=28;j>=0;j-=4)line[k++]="0123456789abcdef"[(src[i]>>j)&15];
        line[k++]=(i+1==n)?'\n':' ';
    }
    sc(4,1,(U)line,k,0,0,0);
}
static U pll[5];
static int pause2ms(void){
    static const U req[2]={0,2000000};
    return sc(162,(U)req,0,0,0,0,0)==0;
}

static const U regs[]={0x108,0x10c,0x110,0x114,0x118,0x140,0x148};
static U values[7];
static const U initial[]={0x200,0x04800000,0x82000000,0x010d0000,0,0,0};
static U ticks[10],polls[4];
static U stats[10],endregs[7];
static int stamp(U *dst){
    return sc(263,1,(U)dst,0,0,0,0)==0;
}
static U silence(Page a){
    for(U i=0;i<7;i++)if(values[i]!=initial[i])return 2;
    U code=3;
    /* 100d7d44, 100d7c2a. IF0 only. */
    put(a,0x114,0x03030000);
    put(a,0x114,0x43030000);
    put(a,0x114,0xc3030000);
    stats[0]=get(a,0x114);
    if(stats[0]!=0xc3030000)goto release;
    put(a,0x108,0x45000200);
    put(a,0x10c,0x0e880000);
    put(a,0x110,0xc2000000);
    stats[1]=get(a,0x108);stats[2]=get(a,0x10c);stats[3]=get(a,0x110);
    if((stats[1]&0xffffa003)!=0x45000000 || stats[2]!=0x0e880000 ||
       (stats[3]&0xf8000000)!=0xc0000000)goto stop;
    /* Stock 100dafce supplies data before 100d7f44 sets TX start.
       One zero only while stopped. Poll start with an upper bound. */
    if(!(stats[1]&0x200))goto stop;
    put(a,0x104,0);
    stats[8]=1;
    put(a,0x108,stats[1]|0x2000);
    code=4;
    if(!stamp(&stats[4]))goto stop;
    for(U j=0;j<4096;j++){
        stats[9]=get(a,0x108);
        if(stats[9]&0x2000)break;
    }
    if(!(stats[9]&0x2000))goto stop;
    for(U j=0;j<524288 && stats[8]<4096;j++){
        U v=a[0x108/4];polls[stats[8]>>10]++;
        stats[9]=v;
        if((v&0xffffa003)!=0x45002000)break;
        /* Require ready even when the firmware would allow a bypass. */
        if(v&0x200){a[0x104/4]=0;stats[8]++;if(!(stats[8]&1023) && !stamp(ticks+2*(stats[8]>>10)))break;}
    }
    if(stamp(&stats[6]) && stats[8]==4096)code=0;
    pause2ms();
stop:
    put(a,0x108,get(a,0x108)&~0x2000u);
    for(U i=0;i<16384;i++)if(!(get(a,0x108)&0x2000))break;
    put(a,0x110,initial[2]);
    put(a,0x10c,initial[1]);
    put(a,0x108,initial[0]);
release:
    put(a,0x114,0x43030000);
    put(a,0x114,0x03030000);
    put(a,0x114,initial[3]);
    pause2ms();
    for(U i=0;i<7;i++){
        endregs[i]=get(a,regs[i]);
        if(endregs[i]!=initial[i])code=8;
    }
    return code;
}
static U sample(Page clk,Page audio){
    pll[0]=get(clk,0x28);
    if(pll[0]!=0x310041d0 || (get(clk,0x38)&0x300000) ||
       get(clk,0x10)!=0x32000000)return 9;
    U code=9;
    put(clk,0x28,pll[0]&~0x40u);
    pll[1]=get(clk,0x28);
    if(pll[1]==0x31004190 && pause2ms() && get(clk,0x28)==pll[1]){
        put(clk,0x28,pll[1]&~0x80u);
        pll[2]=get(clk,0x28);
        if(pll[2]==0x31004110 && pause2ms() && get(clk,0x28)==pll[2] && !(get(clk,0x38)&0x300000)){

            for(U i=0;i<7;i++)values[i]=get(audio,regs[i]);
            code=silence(audio);
        }
    }
    U v=get(clk,0x28);
    if(!(v&0x80))put(clk,0x28,v|0x80);
    pll[3]=get(clk,0x28);
    if(!(pll[3]&0x40))put(clk,0x28,pll[3]|0x40);
    pll[4]=get(clk,0x28);
    return pll[4]==pll[0]?code:9;
}
__attribute__((noreturn)) void _start(void){
    U code=1;
    U fd=sc(5,(U)"/dev/mem",0x101002,0,0,0,0);
    if(fd<0xfffff001){

        U a=sc(192,0,4096,3,1,fd,0x2c080);
        U clk=sc(192,0,4096,3,1,fd,0x4281);
        if(a && a<0xfffff000 && clk && clk<0xfffff000)
            code=sample((Page)clk,(Page)a);
    }
    static char buf[]="status=0 IF0\n";
    buf[7]=(char)('0'+code);
    sc(4,1,(U)buf,sizeof(buf)-1,0,0,0);
    dump(pll,5);
    dump(values,7);dump(stats,10);dump(endregs,7);dump(ticks,10);dump(polls,4);
    sc(1,code,0,0,0,0,0);
    __builtin_unreachable();
}
