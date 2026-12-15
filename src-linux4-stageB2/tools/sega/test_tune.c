#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <assert.h>
#include "md_tune.h"
int main(void){
    struct roll_state state={0};
    for(int i=0;i<4096;i++)assert(md_input(&state,0,i,i)==(unsigned)i);
    for(int j=0;j<2;j++){
        unsigned key=j?MD_X:MD_Z,dir=j?MD_LEFT:MD_RIGHT;
        for(int i=0;i<RUN_TICKS+ROLL_TICKS+5;i++)
            assert(md_input(&state,1,key,i?0:key)==(i<RUN_TICKS?dir:i<RUN_TICKS+ROLL_TICKS?MD_DOWN:0));
        assert(md_input(&state,1,key,key)==dir);
        assert(md_input(&state,1,MD_START,MD_START)==MD_START);
        assert(md_input(&state,1,0,0)==0);
        assert(md_input(&state,1,key,key)==dir);
        assert(md_input(&state,1,MD_Y,MD_Y)==MD_A);
        assert(md_input(&state,1,0,0)==0);
        for(int i=0;i<40;i++)assert(md_input(&state,1,dir,0)==dir);
        assert(md_input(&state,1,key|dir,key)==MD_DOWN);
        assert(md_input(&state,1,MD_MODE|dir,MD_MODE)==MD_DOWN);
    }
    for(int n=0;n<5;n++) for(int lag=0;lag<100000;lag+=500){
        assert(md_show(lag,20000,16667,n,1));
        if(n>=2)assert(md_show(lag,20000,16667,n,0));
    }
    uint16_t a[320],b[256];
    for(unsigned i=0;i<320;i++)a[i]=i*31;
    for(unsigned w=256;w<=320;w+=64){
        md_row(b,a,w);
        for(unsigned i=0;i<256;i++)assert(b[i]==a[i*w/256]);
    }
    puts("PASS all plain masks, both shoulder directions, jump, pause, roll, frame skip bound, 256/320 pixels");
}
