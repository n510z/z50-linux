/* Linux ARMv7 Z50 ID probe. Only GPIO3 SDOUT + 4-wire configuration (volatile). Temporary PLL3 bits 6 and 7. No power rail or pinmux changes.
 * Run only on a quiet system after separate pin and ownership checks. */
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
static U trace[10][9],count,low;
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
static U check(Page g,Page s,U *id){
    if(!pins(g))return 2;
    if(!idle(s) || (get(s,72)&511)!=16 || get(s,96)!=0)return 3;
    int changed=matches(s,reset);
    if(!changed && !matches(s,setup))return 4;
    if(changed)program(s,setup);
    U status=5,dummy=0;
    for(U i=0;i<5;i++){
        if(!matches(s,setup) || !idle(s) || !pins(g)){status=5;break;}
        put(g,20,0x00010000);
        delay();
        low=get(g,20);
        int ok=0;
        if(!(low&1)){
            if(i==1)ok=pair(s,0x0202,0x0002);
            else if(i==2)ok=pair(s,0x005e,0x0020);
            else ok=xfer(s,0x800f,&dummy) && xfer(s,0,id);
        }
        delay();
        put(g,20,0x00010001);
        delay();
        if(!ok || !pins(g)){status=6;break;}
        if(i==0){
            if(*id==0)continue;
            if(*id!=0x6243){status=7;break;}
            i=3; /* already responding. Skip both writes, confirm ID once. */
            continue;
        }
        if(i<3)continue;
        if(*id!=0x6243){status=7;break;}
        status=0;
    }
    if(changed && get(s,60)==0)program(s,reset);
    if(!matches(s,changed?reset:setup) || !idle(s) || !pins(g))return 8;
    return status;
}
static U pll[5];
static int pause2ms(void){
    static const U req[2]={0,2000000};
    return sc(162,(U)req,0,0,0,0,0)==0;
}
static U timed_check(Page g,Page s,Page clk,U *id){
    if(!pins(g))return 2;
    if(!idle(s) || (get(s,72)&511)!=16 || get(s,96)!=0)return 3;
    if(!matches(s,reset))return 4;
    pll[0]=get(clk,0x28);
    if(pll[0]!=0x310041d0 || (get(clk,0x38)&0x300000) ||
       get(clk,0x10)!=0x32000000)return 9;
    U code=9;
    put(clk,0x28,pll[0]&~0x40u);
    pll[1]=get(clk,0x28);
    if(pll[1]==0x31004190 && pause2ms() && get(clk,0x28)==pll[1]){
        put(clk,0x28,pll[1]&~0x80u);
        pll[2]=get(clk,0x28);
        if(pll[2]==0x31004110 && pause2ms() && get(clk,0x28)==pll[2])
            code=check(g,s,id);
    }
    U v=get(clk,0x28);
    if(!(v&0x80))put(clk,0x28,v|0x80);
    pll[3]=get(clk,0x28);
    if(!(pll[3]&0x40))put(clk,0x28,pll[3]|0x40);
    pll[4]=get(clk,0x28);
    return pll[4]==pll[0]?code:9;
}
__attribute__((noreturn)) void _start(void){
    U code=1,id=0;
    U fd=sc(5,(U)"/dev/mem",0x101002,0,0,0,0);
    if(fd<0xfffff001){
        U g=sc(192,0,4096,3,1,fd,0x4282);
        U s=sc(192,0,4096,3,1,fd,0x2c0a0);
        U clk=sc(192,0,4096,3,1,fd,0x4281);
        if(g && s && clk && clk<0xfffff000 && g<0xfffff000 && s<0xfffff000)
            code=timed_check((Page)g,(Page)(s+0x600),(Page)clk,&id);
    }
    static char buf[]="status=0 id=0000\n";
    buf[7]=(char)('0'+code);
    for(U j=0;j<4;j++)buf[15-j]="0123456789abcdef"[(id>>(4*j))&15];
    sc(4,1,(U)buf,sizeof(buf)-1,0,0,0);
    dump(pll,5);dump(&low,1);
    for(U i=0;i<count;i++)dump(trace[i],9);
    sc(1,code,0,0,0,0,0);
    __builtin_unreachable();
}
