/* Mega Drive uses MXYZ SACB RLDU in PicoIn.pad[]. */
enum { MD_UP=1, MD_DOWN=2, MD_LEFT=4, MD_RIGHT=8, MD_B=16, MD_C=32, MD_A=64,
       MD_START=128, MD_Z=256, MD_Y=512, MD_X=1024, MD_MODE=2048 };
enum { RUN_TICKS=26, ROLL_TICKS=8 };
struct roll_state { unsigned dir,remaining,held,run; };

static inline unsigned md_input(struct roll_state *s, int assist, unsigned raw, unsigned edge){
    if(!assist)return raw;
    unsigned pad=raw&255;
    if(raw&MD_Y)pad|=MD_A;
    if(raw&MD_MODE)pad=(pad&~15u)|MD_DOWN;
    unsigned shoulder=edge&(MD_X|MD_Z);
    unsigned dir=shoulder==MD_X?MD_LEFT:shoulder==MD_Z?MD_RIGHT:0;
    if(dir){
        s->dir=dir;
        s->remaining=ROLL_TICKS+RUN_TICKS-(s->held==dir?s->run:0);
    }
    /* Steering against a shortcut, jumping or pausing takes priority. */
    if((pad & (MD_UP|MD_DOWN|MD_A|MD_B|MD_C|MD_START)) ||
       (pad & (s->dir==MD_LEFT?MD_RIGHT:MD_LEFT)) ||
       (raw&(MD_X|MD_Z))==(MD_X|MD_Z)){
        s->remaining=0;
    }
    if(s->remaining){
        pad=(pad&~15u)|(s->remaining>ROLL_TICKS?s->dir:MD_DOWN);
        s->remaining--;
    }
    unsigned h=pad&(MD_LEFT|MD_RIGHT);
    if(h!=s->held || !h || (pad&~(MD_LEFT|MD_RIGHT)))s->run=0;
    s->held=h;
    if(h && s->run<RUN_TICKS)s->run++;
    return pad;
}

/* When the ARM core is behind, reserve time for the next logic/audio tick.
 * Never omit more than two pictures. Small lateness keeps the old policy. */
static inline int md_show(int64_t lag,int64_t since,int period,unsigned skipped,unsigned edge){
    if(edge || skipped>=2)return 1;
    if(lag>=period && since<period*2+period/2)return 0;
    return skipped || lag<period/4 || since>=2*period;
}

/* 320 -> 256, exactly floor(x*320/256) as before. Consecutive groups
 * retain the first four words out of five. Source may be halfword aligned. */
static inline void md_row(uint16_t *dst,const uint16_t *src,unsigned width){
    if(width==256){memcpy(dst,src,512);return;}
    for(unsigned i=0;i<64;i++,dst+=4,src+=5)memcpy(dst,src,8);
}
