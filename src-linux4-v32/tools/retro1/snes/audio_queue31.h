/* Nonblocking producer for the Z50 SNES frontend. Frames are stereo pairs.
 * Keep ~80 ms at 32040 Hz. The queue lives only in the running game. */
enum { CAP31=2560 };
static struct {
    int16_t pairs[CAP31*2];
    unsigned head,used,dropped,ticks;
} queue31;
static void flush31(void){
    if(!pcm27.dev){queue31.head=queue31.used=0;return;}
    /* Bound the cost even if ALSA repeatedly accepts very short writes. */
    for(unsigned pass=0;pass<4 && queue31.used;pass++){
        unsigned n=CAP31-queue31.head;
        if(n>queue31.used)n=queue31.used;
        if(n>1024)n=1024;
        size_t sent=write27(queue31.pairs+2*queue31.head,n);
        if(!pcm27.dev){queue31.head=queue31.used=0;return;}
        if(!sent||sent>n)return;
        queue31.head=(queue31.head+(unsigned)sent)%CAP31;
        queue31.used-=(unsigned)sent;
        if(sent<n)return;
    }
}
static void enqueue31(const int16_t *data,size_t frames){
    if(!pcm27.dev||!frames)return;
    if(frames>CAP31){
        size_t excess=frames-CAP31;
        queue31.dropped+=(unsigned)excess;
        data+=2*excess;
        frames=CAP31;
    }
    if(queue31.used+frames>CAP31){
        /* A long stall must not leave old sound playing behind the game. */
        unsigned excess=(unsigned)(queue31.used+frames-CAP31);
        queue31.head=(queue31.head+excess)%CAP31;
        queue31.used-=excess;
        queue31.dropped+=excess;
    }
    unsigned at=(queue31.head+queue31.used)%CAP31;
    unsigned first=CAP31-at;
    if(first>frames)first=(unsigned)frames;
    memcpy(queue31.pairs+2*at,data,first*2*sizeof(*data));
    if(frames>first)memcpy(queue31.pairs,data+first*2,(frames-first)*2*sizeof(*data));
    queue31.used+=(unsigned)frames;
}
static size_t samples27(const int16_t *data,size_t frames){
    if(!pcm27.dev)return frames;
    if(queue31.used)flush31();
    enqueue31(data,frames);
    flush31();
    return frames;
}
static void audio(int16_t l,int16_t r){
    if(!pcm27.dev)return;
    const int16_t pair[2]={l,r};
    enqueue31(pair,1);
    if(++queue31.ticks==256){queue31.ticks=0;flush31();}
}
