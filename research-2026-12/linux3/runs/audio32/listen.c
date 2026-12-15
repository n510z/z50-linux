/* Experimental Z50 C2.60 PCM sink. Serialized by init. No DMA. */
typedef unsigned U;
typedef volatile U *Page;
static inline U sc(U nr,U a,U b,U c,U d,U e,U f){
    register U r0 asm("r0")=a,r1 asm("r1")=b,r2 asm("r2")=c,
               r3 asm("r3")=d,r4 asm("r4")=e,r5 asm("r5")=f,r7 asm("r7")=nr;
    asm volatile("svc 0":"+r"(r0):"r"(r1),"r"(r2),"r"(r3),"r"(r4),"r"(r5),"r"(r7):"memory","cc");
    return r0;
}

static const struct {unsigned short family;char name[108];} sa={1,"/run/z50-x/root/run/z50-control/pcm31"};
static const char *argv[]={"/run/pcm33",0};
static void quit(U rc){sc(1,rc,0,0,0,0,0);__builtin_unreachable();}
void _start(void){
 U fd=sc(281,1,5,0,0,0,0);
 if(fd>1023||sc(282,fd,(U)&sa,sizeof(sa),0,0,0))quit(31);
 if(sc(212,(U)sa.name,0,1000,0,0,0)||sc(15,(U)sa.name,0660,0,0,0,0)||sc(284,fd,1,0,0,0,0))quit(32);
 U c=sc(285,fd,0,0,0,0,0);
 sc(10,(U)sa.name,0,0,0,0,0);sc(6,fd,0,0,0,0,0);
 if(c>1023||sc(63,c,0,0,0,0,0))quit(33);
 if(c)sc(6,c,0,0,0,0,0);
 sc(11,(U)argv[0],(U)argv,0,0,0,0);quit(34);
}
