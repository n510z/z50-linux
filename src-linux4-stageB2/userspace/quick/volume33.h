/* One scale for every PCM client. 10 = unity, 20 = +6 dB, 30 = +12 dB.
 * Saturate before narrowing. The speaker helper still applies its limiter. */
static inline int gain33(unsigned level){
    return level<=20 ? (int)level*10 : (int)(level-10)*20;
}
static inline int16_t scale33(int16_t in,int gain){
    int x=(int)in*gain/100;
    return x>32767?32767:x< -32768?-32768:(int16_t)x;
}
