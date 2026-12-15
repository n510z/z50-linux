/* Experimental Z50 C2.60 PCM sink. Serialized by init. HDMAC1 DMA through /dev/z50pcm
 * with a bounded wait and PIO fallback after a clean stop. */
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
static U trace[16][9],count;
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
/* The host cannot supply registers or amplifier levels. */
static Page G,S;

/* Capture and verify the idle state before enabling the output. */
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
/* Audio-only session. fd 0 is an accepted local SOCK_SEQPACKET socket.
 * One message = 1..512 mono S16_LE samples at 16 kHz. No user parameters
 * select registers, gain limits or physical addresses. */
static short packet[513];
static U pos31,used31,diag[9],profile[3][10],fifo_stats[6];
static int stamp(U *dst);
static int recv31(void){
    U n=sc(3,0,(U)packet,sizeof(packet),0,0,0);
    if(n==(U)-11 || n==(U)-4)return -1;
    if(!n || (n&1) || n>1024)return 0;
    used31=n/2;pos31=0;
    return 1;
}
static int load_stream(void){
    if(sc(55,0,4,2048,0,0,0))return 0;
    for(U retry=0;retry<100;retry++){
        int r=recv31();
        if(r>=0)return r;
        if(!waitms(2))return 0;
    }
    return 0;
}
static inline int ready31(void){
    U v=tx[0x108/4],a=tx[0x110/4];
    if((v&0xffffa003)!=0x45002000 || (a&0xe0000000)!=0xc0000000)return -1;
    if(a&0x2000000){++fifo_stats[0];return 1;}
    if(v&512){++fifo_stats[1];return 1;}
    return 0;
}
/* Match input duration to observed IF0 throughput. Re-evaluate over 4096
 * output words. Clamp isolated scheduler delays and slew gently. Q12 units. */
static U rateStep32(U prior,U elapsed){
    if(elapsed<224000 || elapsed>288000)return prior;
    U measured=(elapsed*2+62)/125;
    if(measured>4506)measured=4506;
    if(measured<3686)measured=3686;
    return (prior*3+measured+2)>>2;
}
static U playpcm(void){
    U start[2],now[2],last=0,quiet=0,consecutive=0;
    U step=4096,phase=0,window=0;
    int previous=0,older=0,latest=0;
    if(!stamp(start))return 3;
    for(U block=0;block<1800000;block++){
        if(!(block%64)){
            if((readreg(0x2f)&0x10003)||readreg(15)!=0x6243||(readreg(0x31)&0x100d3)!=0xc0)return 2;
        }
        if(!stamp(now))return 3;
        U dt=now[0]-start[0];
        if(dt>=3600)return 0;
        U us=dt*1000000+now[1]/1000-start[1]/1000;
        if(us<last || us-last>500000)return 3;
        if(us-last>fifo_stats[2])fifo_stats[2]=us-last;
        last=diag[0]=us;
        if(!(block&63)){
            if(block)step=rateStep32(step,us-window);
            window=us;
        }
        if(get(tx,0x110)&0x20000)fifo_stats[4]++;
        U n=0;
        for(U poll=0;poll<16384 && n<64;poll++){
            int ready=ready31();
            if(ready<0)return 3;
            if(!ready){
                U req[2]={0,80000};
                if(sc(162,(U)req,0,0,0,0,0))return 3;
                ++fifo_stats[3];continue;
            }
            phase+=step;
            while(phase>=4096 && !quiet){
                if(pos31==used31){
                    int r=recv31();
                    if(!r)return 0;
                    if(r<0){
                        quiet=32;
                        if(++consecutive>=500)return 0;
                        break;
                    }
                    consecutive=0;
                }
                phase-=4096;
                older=latest;latest=packet[pos31++];diag[1]++;
            }
            int v;
            if(quiet){
                quiet--;v=previous*7/8;fifo_stats[5]++;
                phase=0;older=latest=v;
            }else{
                int sample=(older*(4096-(int)phase)+latest*(int)phase)>>12;
                int mag=sample<0?-sample:sample;
                if(mag>6000)mag=6000+((mag-6000)>>4);
                v=sample<0?-mag:mag;
            }
            previous=v;
            U pair=(unsigned short)v;
            tx[0x104/4]=pair|(pair<<16);
            ++n;
        }
        if(n!=64)return 3;
    }
    return 3;
}
/* DMA path (audio-hw/stageB/z50_pcm_dma.c). The helper sleeps in read() on the socket and
 * in write() on the ring: about one wakeup per game frame instead of one per 4 FIFO words.
 * The kernel plays silence when nothing arrives. Same resampler and limiter as playpcm. */
#define Z50PCM_START 0x7a50u      /* _IO('z',0x50) */
#define Z50PCM_STOP 0x7a51u       /* _IO('z',0x51) */
#define Z50PCM_STATUS 0x80247a52u /* _IOR('z',0x52,36 bytes) */
static U st33[9],step33=4096,phase33=4096,words33[640];
static int older33,latest33;
static U mode33;
static U detail[9],priorMask;
static void pinStartup(void){
    U one=2,prior=0;
    if(sc(242,0,sizeof(prior),(U)&prior,0,0,0)==sizeof(prior) && prior==3 &&
       !sc(241,0,sizeof(one),(U)&one,0,0,0))priorMask=prior;
    detail[5]=priorMask;
}
static void unpinStartup(void){
    if(priorMask && !sc(241,0,sizeof(priorMask),(U)&priorMask,0,0,0))priorMask=0;
}
static U conv33(U *out,U max){
    U n=0;
    while(n<max){
        while(phase33>=4096){
            if(pos31==used31)return n;
            phase33-=4096;older33=latest33;latest33=packet[pos31++];diag[1]++;
        }
        int sample=(older33*(4096-(int)phase33)+latest33*(int)phase33)>>12;
        int mag=sample<0?-sample:sample;
        if((U)mag>detail[6])detail[6]=(U)mag;
        if(mag>6000){detail[7]++;mag=6000+((mag-6000)>>4);}
        if(mag)detail[8]++;
        int v=sample<0?-mag:mag;
        U pair=(unsigned short)v;
        out[n++]=pair|(pair<<16);
        phase33+=step33;
    }
    return n;
}
static U warm,calibration[4];
static int openDMA33(U *dest){
    if(sc(33,(U)"/run/z50-log/PCM33.OFF",0,0,0,0,0)!=(U)-2)return -1;
    U fd=sc(5,(U)"/dev/z50pcm",0x80001,0,0,0,0);
    detail[3]=fd;if(fd>=0xfffff001)return -1;
    U begun=sc(54,fd,Z50PCM_START,0,0,0,0);
    detail[4]=begun;if(begun){sc(6,fd,0,0,0,0,0);return begun==(U)-117?3:-1;}
    *dest=fd;
    return 0;
}
static int endWarm(void){
    if(!warm)return 0;
    U err=sc(54,warm,Z50PCM_STOP,0,0,0,0);
    sc(6,warm,0,0,0,0,0);warm=0;
    return err!=0;
}
static int validWarm(void){
    if(sc(54,warm,Z50PCM_STATUS,(U)st33,0,0,0))return 0;
    return st33[8]==1 && st33[6]==0 && st33[3]>=2 && st33[2]==st33[3];
}
/* A slow PIO test under load cannot certify a working clock. Independently
 * time another 4096 silent words on the actual DMA while the amp is off.
 * Keep the same timing window, require continuous progress and PLL lock. */
static int silentClock33(void){
    U a[2],b[2],first;
    if((readreg(0x2f)&0x10003) || readreg(15)!=0x6243 || readreg(0x31)!=16 ||
        (readreg(0x231)&0x10020)!=32 || ready31()<0)return 0;
    if(openDMA33(&warm) || !validWarm() || !stamp(a))return 0;
    first=st33[3];
    for(U i=0;i<96;i++){
        if(!waitms(4) || !validWarm() || !stamp(b))return 0;
        U n=st33[3]-first;
        if(b[0]-a[0]>1 || n>22)return 0;
        U us=(b[0]-a[0])*1000000+b[1]/1000-a[1]/1000;
        calibration[0]=us;calibration[1]=n;
        if(us>480000)return 0;
        if(n<16)continue;
        if(us*16<215000*n || us*16>370000*n)return 0;
        if((readreg(0x231)&0x10020)!=32 || (readreg(0x2f)&0x10003))return 0;
        calibration[2]=1;calibration[3]=st33[4];
        return 1;
    }
    return 0;
}
static int playdma(void){
    U fd=0;
    if(warm){
        if(!validWarm())return 3;
        fd=warm;warm=0;
    }else{
        int rc=openDMA33(&fd); if(rc)return rc;
    }
    /* Keep the socket nonblocking. poll() limits the silence interval so that
       a stalled producer cannot hold the codec indefinitely. */
    mode33=1;
    unpinStartup();
    sc(97,0,0,0,0,0,0);
    U start[2],now[2],packets=0,idle=0,fresh=1; /* fresh: the packet load_stream kept */
    int code=0;
    if(!stamp(start))code=3;
    while(!code){
        if(fresh){
            for(U n;!code && (n=conv33(words33,640));){
                U off=0,retries=0;
                while(off<n*4){
                    U sent=sc(4,fd,(U)words33+off,n*4-off,0,0,0);
                    if((sent==(U)-4 || sent==(U)-11) && retries++<3)continue;
                    if(!sent || (sent&3) || sent>n*4-off){code=-1;break;}
                    off+=sent;
                }
            }
            if(code)break;
            /* Hold ~64 ms in the ring: consume input up to 10% faster or slower. */
            if(!(packets&15) && !sc(54,fd,Z50PCM_STATUS,(U)st33,0,0,0)){
                int want=4096+((int)(st33[1]-st33[0])-1024)/8;
                if(want<3686)want=3686;
                if(want>4506)want=4506;
                step33=(step33*3+(U)want+2)>>2;
            }
            if(!(packets&63) &&
               ((readreg(0x2f)&0x10003)||readreg(15)!=0x6243||(readreg(0x31)&0x100d3)!=0xc0)){code=2;break;}
            if(!stamp(now)){code=3;break;} /* same clock rule as playpcm, ~50 calls/s */
            if(now[0]-start[0]>=3600)break;
            fresh=0;
        }
        struct {int fd; short events,revents;} wait={0,1,0};
        int ready=(int)sc(168,(U)&wait,1,250,0,0,0);
        if(ready<0 && ready!=-4){code=-1;break;}
        if(ready<=0){if(++idle>=4)break;continue;}
        int r=recv31();
        if(r<0){if(++idle>=4)break;continue;}
        if(!r)break;
        idle=0;packets++;fresh=1;
    }
    if(!sc(54,fd,Z50PCM_STATUS,(U)st33,0,0,0)){
        fifo_stats[0]=st33[3];fifo_stats[1]=st33[4];fifo_stats[2]=st33[5];
        fifo_stats[3]=st33[6];fifo_stats[4]=st33[7];
    }
    fifo_stats[5]=packets|0x80000000u; /* top bit: DMA path was used */
    U stopped=sc(54,fd,Z50PCM_STOP,0,0,0,0);
    sc(6,fd,0,0,0,0,0);
    if(stopped)return 3;
    if(code<0){
        mode33=2;
        sc(97,0,0,(U)-8,0,0,0);
        if(ready31()<0)return 3;
    }
    return code;
}
static U playany(void){
    int r=playdma();
    unpinStartup();
    return r>=0?(U)r:playpcm();
}
static U checkclock(void){
    U id=readreg(15);
    if(!id){
        if(readreg(15)!=0 || !io(8,0x9c4,0)||!io(0x81,1,0)||!io(0x202,2,0)||
           !io(0x5e,0x20,0)||!io(0x7c,9,0)||!waitms(5))return 7;
        id=readreg(15);
    }
    if(id!=0x6243 || readreg(15)!=0x6243)return 7;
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
    /* Refuse a different clock configuration. Physical Z50 runs took
       ~64-73 ms per 1024 words. Never drive the speaker on a stalled TX. */
    U *t=profile[diag[3]-1];
    U elapsed=(t[8]-t[0])*1000000+t[9]/1000-t[1]/1000;
    detail[0]=elapsed;
    if(t[8]-t[0]>1 || elapsed<215000 || elapsed>900000)return 11;
    if(elapsed>370000 && !silentClock33())return 11;
    /* Limit start latency to the last available packet while the codec settles. */
    for(U i=0;i<16;i++){
        int r=recv31();
        if(!r)return 0;
        if(r<0)break;
    }
    if(first[0x33]!=3 || first[0x28] || first[0x31]!=16 || readreg(0x29) || readreg(0x69) ||
        readreg(0x1b)!=16 || readreg(0xa)!=0xc0 || readreg(0xb)!=0xc0 ||
        (readreg(0x2f)&0x10003))return 5;
    if(first[0x63]||first[0x69]||first[0x6b]!=0x13f||first[0x6d]>255)return 5;
    if(warm && !validWarm())return 11;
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
    return playany();
}
static U codec(void){
    if(!pins(G)||!idle(S)||!matches(S,reset)||(get(S,72)&511)!=16||get(S,96))return 5;
    program(S,setup);
    U code=checkclock();detail[1]=code;
    if(endWarm())code=8;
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
    other[2]=get(a,0x214); detail[2]=other[2];
    // Divider enable may still be clearing. Only wait for this one bit.
    for(U n=0; n<3 && other[2]==(other[0]|0x40000000u); n++){
        if(!pause2ms())break;
        other[2]=get(a,0x214);
    }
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
    /* Normal CFS scheduling, prefer the short FIFO service over rendering.
       The startup timing check still rejects slow or stalled output. */
    sc(97,0,0,(U)-8,0,0,0);
    if(!load_stream()){sc(1,10,0,0,0,0,0);__builtin_unreachable();}
    pinStartup();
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
    unpinStartup();
    static char buf[]="status=0 IF0\n";
    buf[7]=code==11?'T':(char)('0'+code);
    sc(4,1,(U)buf,sizeof(buf)-1,0,0,0);
    dump(pll,5);dump(gates,5);dump(other,4);
    dump(values,7);dump(stats,10);dump(endifregs,7);
    for(U j=0;j<3;j++)dump(profile[j],10);
    dump(fifo_stats,6);dump(diag,9);dump(irq,6);dump(error,4);dump(diff,4);
    for(U i=0;i<N;i++){U row[]={regs[i],first[regs[i]]};dump(row,2);}
    dump(calibration,4);dump(detail,9);
    if(mode33==1)sc(4,1,(U)"mode=DMA\n",9,0,0,0);
    else if(mode33==2)sc(4,1,(U)"mode=DMA-to-PIO\n",16,0,0,0);
    else sc(4,1,(U)"mode=PIO-or-no-start\n",21,0,0,0);
    sc(1,code,0,0,0,0,0);
    __builtin_unreachable();
}
