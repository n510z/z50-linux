/* Integrate input stereo frames over each mono sample period, carrying
 * fractional input and output boundaries across MOV and SNES callbacks.
 * At 32040 and 48000 Hz the accumulator fits in a signed 32-bit word. */
struct rate31 { unsigned rate,phase; int sum; };
static unsigned mono31(struct rate31 *s,const int16_t *src,unsigned count,int16_t *out){
    unsigned n=0;
    for(unsigned i=0;i<count;i++){
        int x=((int)src[2*i]+src[2*i+1])/2;
        unsigned left=16000,need=s->rate-s->phase;
        if(left>=need){
            s->sum+=x*(int)need;
            out[n++]=(int16_t)(s->rate==48000?s->sum/48000:s->sum/32040);
            left-=need;
            s->sum=0;s->phase=0;
        }
        s->sum+=x*(int)left;
        s->phase+=left;
    }
    return n;
}
