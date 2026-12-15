/* RAM only. Z50 IF0 + WM8962 FLL handshake. One complete test track after fresh lock. No DMA. */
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

/* Clock test with codec, analog output stays OFF. */
static U first[0x249],error[4],dirty[0x249],diff[4],irq[6];
static const U regs[]={0x9b,0x9c,0x9d,0xa0,0xa1,0xa2,0x248,7,0x38,8,0x33,0x1a,0x28,0x31,0x63,0x69,0x6b,0x6d,0x19,0x1c};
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

static Page tx;
static U count0;
/* Kevin MacLeod, Monkeys Spinning Monkeys (CC BY 4.0), see song31-LICENSE.txt.
   One complete, pre-attenuated signed companded track in tmpfs. */
#define NSAMPLES 2001189u
static signed char song[NSAMPLES];
static int load_song(void){
    U fd=sc(5,(U)"/run/song31.raw",0xa0800,0,0,0,0);
    if(fd>=0xfffff001)return 0;
    U pos=0;
    while(pos<NSAMPLES){
        U n=sc(3,fd,(U)song+pos,NSAMPLES-pos,0,0,0);
        if(!n || n>NSAMPLES-pos)break;
        pos+=n;
    }
    sc(6,fd,0,0,0,0,0);
    return pos==NSAMPLES;
}
static U diag[9],profile[3][10],fifo_stats[6];
static int stamp(U *dst);
static inline int ready31(void){
    U v=tx[0x108/4],a=tx[0x110/4];
    if((v&0xffffa003)!=0x45002000 || (a&0xe0000000)!=0xc0000000)return -1;
    /* C2.60 100d873e..100d874e: EINTO or INTO, once per AUODLR word. */
    if(a&0x2000000){++fifo_stats[0];return 1;}
    if(v&512){++fifo_stats[1];return 1;}
    return 0;
}
static U playpcm(void){
    U begin[2],now[2],last=0,step=1024,base_count=0,base_us=0;
    if(!stamp(begin))return 3;
    for(U block=0;block<420000;block++){
        if(!(block%128)){
            if((readreg(0x2f)&0x10003)||readreg(15)!=0x6243||(readreg(0x31)&0x100d3)!=0xc0)return 2;
            if(get(tx,0x110)&0x20000000)return 2;
        }
        if(!stamp(now))return 3;
        U dt=now[0]-begin[0];
        if(dt>127)return 3;
        U us=dt*1000000+now[1]/1000-begin[1]/1000;
        if(us<last || us-last>500000)return 3;
        if(us-last>fifo_stats[2])fifo_stats[2]=us-last;
        last=diag[0]=us;
        U frame=(us*2)/125;
        if(frame>=NSAMPLES)return diag[1]>1000000?0:3;
        if(us>=300000 && !diag[2])diag[2]=diag[1];
        if(us-base_us>=100000){
            U num=((us-base_us)*2/125)*1024;
            U words=diag[1]-base_count;
            if(words<256 || words>65536)return 3;
            step=0;
            for(int j=13;j>=0;j--){
                if((words<<j)<=num){num-=words<<j;step|=1u<<j;}
            }
            if(step<128)step=128;
            if(step>4096)step=4096;
            base_us=us;base_count=diag[1];
            fifo_stats[3]=step;
        }
        U n=0;
        for(U poll=0;poll<131072 && n<32;poll++){
            int ready=ready31();
            if(ready<0)return 3;
            if(!ready)continue;
            U pos=frame+(n*step>>10);
            int s=pos<NSAMPLES?song[pos]:0;
            int val=s*s*25>>6;
            if(s<0)val=-val;
            U pair=(unsigned short)val;
            tx[0x104/4]=pair|(pair<<16);
            ++diag[1];++n;
        }
        if(n!=32)return 3;
    }
    return 3;
}
static U checkclock(void){
    if(readreg(15)!=0x6243 || readreg(15)!=0x6243)return 7;
    /* C2.60 table 0, SW_RESET and PLL_RESET. No amplifier in this stage.
       Read-back is unavailable between reset and re-arming GPIO3/SDOUT. */
    if(readreg(0x19)||readreg(0x1a)||readreg(0x31)!=16||readreg(0x6e)!=2||
       readreg(8)!=0x9c4||readreg(0x9b)!=12||readreg(0x231)&0x10020||
       !(readreg(0x30)&2)||(readreg(0x2f)&0x10003))return 5;
    if(!io(15,0x6243,0)||!waitms(5)||!io(127,0,0)||!waitms(5))return 7;
    if(!io(8,0x9c4,0)||!io(0x81,1,0)||!io(0x202,2,0)||!io(0x5e,0x20,0)||
       !io(0x7c,9,0)||!waitms(5)||readreg(15)!=0x6243||readreg(15)!=0x6243)return 7;
    for(U i=0;i<N;i++){
        U k=regs[i];first[k]=readreg(k);
        if(first[k]>65535)return 6;
    }
    if(first[0x19]||first[0x1c]||first[8]!=0x9c4 || first[7]!=10 ||
       first[0x9b]!=12||first[0x9c]!=57||first[0x9d]!=0x180||first[0xa2]!=8 ||
       readreg(0x1a)||readreg(0x31)!=16||readreg(0x6e)!=2||readreg(5)!=24||
       readreg(0x17)!=0x100||!(readreg(0x30)&2)||(readreg(0x2f)&0x10003))return 5;
    irq[0]=readreg(0x231);
    if(irq[0]&0x10020)return 3;
#define SET(k,v) do{if(!apply(k,v))return 4;}while(0)
    dirty[0x1c]=1;
    if(!io(0x1c,0x18,0))return 4;
    SET(0x19,0x1c0);
    if(!waitms(60)||readreg(0x1c)!=0x18)return 3;
    SET(7,2);
    SET(0x248,first[0x248]&~0x20u);
    SET(0x9c,0x18);SET(0xa0,0);SET(0xa1,1);
    if(!waitms(10))return 3;
    for(U attempt=0;attempt<3;attempt++){
    if(attempt){
        SET(8,first[8]);
        SET(0x9b,first[0x9b]);
        if(!waitms(10)||readreg(0x231)&0x10020)return 3;
    }
    diag[3]=attempt+1;
    SET(0x9b,9);
    if(!waitms(2))return 3;

    if((first[0x38]&0x1fff)!=0x506)return 5;
    dirty[0x38]=1;
    if(!io(0x38,0x50a,0)||(readreg(0x38)&0x11fff)!=0x50a)return 4;
    SET(8,0xbc4);SET(8,0xbe4);
    if(!stamp(profile[attempt]))return 3;
    for(U j=1;j<=4;j++){
        for(U k=0;k<1048576;k++){
            U t=tx[0x108/4];
            if((t&0xffffa003)!=0x45002000)return 3;
            int ok=ready31();if(ok<0)return 3;
            if(ok){tx[0x104/4]=0;count0++;if((count0&1023)==0)break;}
        }
        if(!stamp(profile[attempt]+2*j) || count0!=4096*attempt+1024*j)return 3;
        if(get(tx,0x110)&0x20000000)return 3;
        irq[j]=readreg(0x231);
        if(irq[j]>65535)return 6;
    }
    if(irq[4]&32)break;
    }
    diag[4]=readreg(0x38);diag[5]=readreg(4);diag[6]=readreg(0x9b);
    diag[7]=readreg(0x248);diag[8]=readreg(8);
    if(!(irq[4]&32)||count0<4096)return 4;
    if(first[0x33]!=3 || first[0x28] || first[0x31]!=16 || readreg(0x29) || readreg(0x69) ||
        readreg(0x1b)!=16 || readreg(0xa)!=0xc0 || readreg(0xb)!=0xc0 ||
        (readreg(0x2f)&0x10003))return 5;
    if(first[0x63]||first[0x69]||first[0x6b]!=0x13f||first[0x6d]>255)return 5;
    SET(0x69,0xb0);
    SET(0x6d,0xc3);
    SET(0x63,2);
    SET(0x6b,0x3f);
    SET(0x33,0x42);
    SET(0x1a,0x190);
    SET(0x28,0x100);
    if(!waitms(15)||(readreg(0x2f)&0x10003))return 2;
    SET(0x31,0xd3);
    if(!waitms(25)||(readreg(0x2f)&0x10003))return 2;
    SET(0x28,0x16f);
    SET(0x31,0xc4);
    if(readreg(5)!=0x10)return 3;
    return playpcm();
}
static U codec(void){
    if(!pins(G)||!idle(S)||!matches(S,reset)||(get(S,72)&511)!=16||get(S,96))return 5;
    program(S,setup);
    U code=checkclock();
    if(dirty[0x1c]){
        if(dirty[0x31])silence(0x31,0xd3);
        if(dirty[0x28])silence(0x28,0x100);
        if(dirty[0x31]){waitms(8);silence(0x31,first[0x31]);waitms(5);}
        if(dirty[0x1a])silence(0x1a,first[0x1a]);
        if(dirty[0x33])silence(0x33,first[0x33]);
        if(dirty[0x6b])silence(0x6b,first[0x6b]);
        if(dirty[8])silence(8,first[8]);
        for(U i=0;i<N;i++){
            U k=regs[i];
            if(k==0x38 && dirty[k])io(k,first[k]&0x1fff,0);
            else if(dirty[k] && k!=8 && k!=0x31 && k!=0x1a && k!=0x33 && k!=0x28)silence(k,first[k]);
        }
        if(!(irq[0]&32) && dirty[0x9b] && (readreg(0x231)&0x10020)==32)io(0x231,32,0);
        irq[5]=readreg(0x231);
        for(U i=0;i<N;i++){
            U k=regs[i],v=readreg(k);
            if(((v^first[k])&(k==0x38?0x11fff:0x1ffff))){++diff[0];diff[1]=k;diff[2]=first[k];diff[3]=v;}
        }
        if(diff[0]||error[3]||readreg(15)!=0x6243||readreg(0x1a)||readreg(0x31)!=16)code=8;
    }
    if(!get(S,60))program(S,reset);
    if(!matches(S,reset)||!pins(G)||!idle(S))return 9;
    return code;
}
static U pll[5];
static int pause2ms(void){
    static const U req[2]={0,2000000};
    return sc(162,(U)req,0,0,0,0,0)==0;
}

static const U ifregs[]={0x108,0x10c,0x110,0x114,0x118,0x140,0x148};
static U values[7];
static const U initial[]={0x200,0x04800000,0x82000000,0x010d0000,0,0,0};
static U stats[10],endifregs[7];
static int stamp(U *dst){
    return sc(263,1,(U)dst,0,0,0,0)==0;
}
static U other[4];
static U locktest(Page a){
    for(U i=0;i<7;i++)if(values[i]!=initial[i])return 2;
    U code=3;
    /* 100d7d44, 100d7c2a. IF0 only. */
    put(a,0x114,0x03030000);
    put(a,0x114,0x43030000);
    /* 100dc452..100dc480: second divider, no TX/RX channel enable. */
    other[0]=get(a,0x214);
    if(other[0]!=0x010d0000){
        put(a,0x114,0x03030000);
        put(a,0x114,initial[3]);
        return 2;
    }
    put(a,0x214,0x03030000);
    put(a,0x214,0x43030000);
    other[1]=get(a,0x214);
    if(other[1]!=0x43030000||!pause2ms())goto release;
    put(a,0x114,0xc3030000);
    stats[0]=get(a,0x114);
    if(stats[0]!=0xc3030000)goto release;

    put(a,0x108,0x45000200);
    put(a,0x10c,0x0e880000);
    put(a,0x110,0xc2000000);
    stats[1]=get(a,0x108);stats[2]=get(a,0x10c);stats[3]=get(a,0x110);
    if(stats[1]!=0x45000200 || stats[2]!=0x0e880000 || stats[3]!=0xc2000000)goto stop;
    put(a,0x104,0);
    put(a,0x108,stats[1]|0x2000);
    for(U j=0;j<4096;j++){
        stats[4]=get(a,0x108);
        if(stats[4]&0x2000)break;
    }
    if(!(stats[4]&0x2000))goto stop;
    tx=a;
    code=codec();
    stats[5]=get(a,0x108);stats[6]=count0;
stop:
    put(a,0x108,get(a,0x108)&~0x2000u);
    for(U i=0;i<16384;i++)if(!(get(a,0x108)&0x2000))break;
    put(a,0x110,initial[2]);
    put(a,0x10c,initial[1]);
    put(a,0x108,initial[0]);
release:
    put(a,0x114,0x43030000);
    put(a,0x214,0x03030000);
    put(a,0x214,other[0]);
    other[2]=get(a,0x214);
    if(other[2]!=other[0])code=8;
    put(a,0x114,0x03030000);
    put(a,0x114,initial[3]);
    pause2ms();
    for(U i=0;i<7;i++){
        endifregs[i]=get(a,ifregs[i]);
        if(endifregs[i]!=initial[i])code=8;
    }
    return code;
}
static U gates[5];
static int release_gates(Page c){
    put(c,0x238,0x100000);
    put(c,0x238,0x200000);
    return !(get(c,0x38)&0x300000);
}
static U sample(Page clk,Page audio){
    pll[0]=get(clk,0x28);
    if(pll[0]!=0x310041d0 || (get(clk,0x38)&0x300000) ||
       get(clk,0x10)!=0x32000000)return 9;
    U code=9;
    gates[0]=get(clk,0x38);
    if(gates[0]&0x300000)return 9;
    put(clk,0x138,0x100000);
    put(clk,0x138,0x200000);
    gates[1]=get(clk,0x38);
    if((gates[1]&0x300000)!=0x300000){release_gates(clk);return 9;}
    put(clk,0x28,pll[0]&~0x40u);
    pll[1]=get(clk,0x28);
    if(pll[1]==0x31004190 && pause2ms() && get(clk,0x28)==pll[1]){
        put(clk,0x28,pll[1]&~0x80u);
        pll[2]=get(clk,0x28);
        if(pll[2]==0x31004110 && pause2ms() && get(clk,0x28)==pll[2] && release_gates(clk) && pause2ms()){
            gates[2]=get(clk,0x38);

            for(U i=0;i<7;i++)values[i]=get(audio,ifregs[i]);
            code=locktest(audio);
        }
    }
    if(get(clk,0x38)&0x300000)release_gates(clk);
    gates[3]=get(clk,0x38);
    U v=get(clk,0x28);
    if(!(v&0x80))put(clk,0x28,v|0x80);
    pll[3]=get(clk,0x28);
    if(!(pll[3]&0x40))put(clk,0x28,pll[3]|0x40);
    pll[4]=get(clk,0x28);
    gates[4]=get(clk,0x38);
    return pll[4]==pll[0] && !(gates[4]&0x300000)?code:9;
}
__attribute__((noreturn)) void _start(void){
    U code=1;
    if(!load_song()){sc(1,10,0,0,0,0,0);__builtin_unreachable();}
    U fd=sc(5,(U)"/dev/mem",0x101002,0,0,0,0);
    if(fd<0xfffff001){

        G=(Page)sc(192,0,4096,3,1,fd,0x4282);
        U sp=sc(192,0,4096,3,1,fd,0x2c0a0);
        S=(Page)(sp+0x600);
        U a=sc(192,0,4096,3,1,fd,0x2c080);
        U clk=sc(192,0,4096,3,1,fd,0x4281);
        if(G && (U)G<0xfffff000 && sp && sp<0xfffff000 && a && a<0xfffff000 && clk && clk<0xfffff000)
            code=sample((Page)clk,(Page)a);
    }
    static char buf[]="status=0 IF0\n";
    buf[7]=(char)('0'+code);
    sc(4,1,(U)buf,sizeof(buf)-1,0,0,0);
    dump(pll,5);dump(gates,5);dump(other,4);
    dump(values,7);dump(stats,10);dump(endifregs,7);
    for(U j=0;j<3;j++)dump(profile[j],10);
    dump(fifo_stats,6);dump(diag,9);dump(irq,6);dump(error,4);dump(diff,4);
    for(U i=0;i<N;i++){U row[]={regs[i],first[regs[i]]};dump(row,2);}
    sc(1,code,0,0,0,0,0);
    __builtin_unreachable();
}
