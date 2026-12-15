#include "start.h"
#include "movpcm27.h"
int main(int argc,char **argv){
    if(argc!=2)return 2;
    for(int k=0;k<3;k++){
        startTrack27(argv[1]);
        if(!pcm27.dev)return 3;
        syncTrack27(k*500);
        for(int j=0;j<500 && track27.cursor<track27.limit;j++){
            pumpTrack27();usleep(1500);
        }
        fprintf(stderr,"MOV32 %d chunks=%u cursor=%lld goal=%lld\n",k,track27.count,(long long)track27.cursor,(long long)track27.limit);
        if(track27.cursor!=track27.limit)return 4;
        stopTrack27();
    }
    return 0;
}
