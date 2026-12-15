/* The core still processes every tick and every input. Only omit rasterization
 * when we are behind. A new button press always gets its own picture. */
static inline int show34(int64_t lag,int64_t elapsed,int period,unsigned skips,unsigned edge){
    if(edge || skips || elapsed>=2*period)return 1;
    return lag<period/4;
}
