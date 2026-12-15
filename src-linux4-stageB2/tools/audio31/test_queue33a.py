"""Offline test of the actual ARM buffering routines. No camera or application build."""
from pathlib import Path
import os,struct,subprocess
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_INTR
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_SP
root=Path(__file__).resolve().parents[2]
p=root/'work/queue-test'
p.mkdir(exist_ok=True,parents=True)
kit=root
zig=kit/'runs/v4/ziglang/zig.exe'
env=dict(os.environ,TEMP=str(p),TMP=str(p),ZIG_GLOBAL_CACHE_DIR=str(p/'cache'))
movie=(kit/'userspace/quick/movpcm27.h').read_text()
src=r"""
typedef unsigned size_t;
typedef short int16_t;
typedef int ssize_t;
typedef long long int64_t;
typedef unsigned long long uint64_t;
static struct {int dev;} pcm27={1};
static int16_t output[24000],input[24000];
static unsigned cap,used,reads,fail,stopped,largest;
void *memcpy(void *out,const void *in,unsigned n){
    for(unsigned i=0;i<n;i++)((char*)out)[i]=((const char*)in)[i];
    return out;
}
static size_t write27(const int16_t *data,unsigned frames){
    if(frames>largest)largest=frames;
    if(fail){pcm27.dev=0;return 0;}
    if(frames>cap)frames=cap;
    if(used+frames>12000)return 0;
    memcpy(output+2*used,data,4*frames);used+=frames;return frames;
}
#include "../../tools/retro1/snes/audio_queue31.h"
#include "../../userspace/quick/resample31.h"
#include "../../userspace/quick/volume33.h"
typedef struct {uint64_t offset,first;unsigned frames;} chunk27;
static struct {int fd;chunk27 *chunks;unsigned count,index;int64_t cursor,limit;} track27;
static void stopTrack27(void){pcm27.dev=0;stopped++;}
static int pread(int fd,void *out,unsigned n,uint64_t off){
    reads++;
    if(off+n>sizeof(input))return -1;
    memcpy(out,(char*)input+(unsigned)off,n);return n;
}
"""+movie[movie.index("static void pumpTrack27"):]+r"""
static chunk27 chunks[100];
#include "../../tools/retro1/snes/pacing34.h"
static unsigned test(void){
    if(!show34(0,20000,20000,0,0) || show34(6000,26000,20000,0,0) ||
       !show34(45000,65000,20000,1,0) || !show34(30000,25000,20000,0,1))return 37;
    if(gain33(0)||gain33(10)!=100||gain33(20)!=200||gain33(30)!=400)return 24;
    for(unsigned i=1;i<=30;i++)if(gain33(i)<=gain33(i-1))return 25;
    if(scale33(-32768,400)!=-32768||scale33(32767,400)!=32767||scale33(-234,0)||scale33(-222,200)!=-444)return 26;
    for(int i=0;i<12000;i++){input[2*i]=i;input[2*i+1]=-i;}
    cap=0;
    if(samples27(input,640)!=640||used||queue31.used!=640)return 1;
    cap=211;samples27(input+1280,640);
    if(used!=422||queue31.used!=858)return 2;
    cap=1024;flush31();
    for(unsigned i=1280;i<10880;i+=640)samples27(input+2*i,640);
    for(unsigned i=10880;i<11080;i++)audio(i,-(int)i);
    flush31();
    if(used!=11080||queue31.used||queue31.dropped)return 3;
    for(unsigned i=0;i<2*used;i++)if(input[i]!=output[i])return 4;
    used=0;cap=0;samples27(input,3000);samples27(input+6000,600);
    if(queue31.used!=1280||queue31.dropped!=2320)return 5;
    cap=1024;flush31();flush31();
    if(used!=1280||queue31.used)return 6;
    for(unsigned i=0;i<2*used;i++)if(input[4640+i]!=output[i])return 7;
    fail=1;samples27(input,640);
    if(pcm27.dev||queue31.used)return 8;
    if(largest!=512)return 24;
    fail=used=0;pcm27.dev=1;
    for(unsigned i=0;i<100;i++)chunks[i]=(chunk27){400*i,100*i,100};
    track27.chunks=chunks;track27.count=100;track27.limit=9201;
    cap=0;pumpTrack27();if(used||track27.cursor||reads!=1)return 9;
    cap=1024;reads=0;pumpTrack27();if(used!=800||reads!=8)return 10;
    cap=31;pumpTrack27();if(used!=831||track27.cursor!=831)return 11;
    cap=1024;for(int i=0;i<15;i++)pumpTrack27();
    if(used!=9201||track27.cursor!=9201||stopped)return 12;
    for(unsigned i=0;i<2*used;i++)if(input[i]!=output[i])return 13;
    track27.limit=15000;pumpTrack27();
    if(used!=10000||stopped)return 14;
    track27.index=0;track27.cursor=0;chunks[0].offset=999999;
    pumpTrack27();if(!stopped||pcm27.dev)return 15;
    for(unsigned k=0;k<3;k++){
        unsigned rate=k==2?16020:(k?32040:48000),frames=rate/4;
        struct rate31 a={rate,0,0},b=a;
        unsigned expected=mono31(&a,input,frames,output),actual=0;
        if(expected!=4000||a.phase||a.sum)return 16;
        for(unsigned i=0;i<frames;){
            unsigned n=k==2 ? 512 : 1024;if(n>frames-i)n=frames-i;
            unsigned packet=mono31(&b,input+2*i,n,output+4000+actual); if(packet>512)return 21; actual+=packet;
            i+=n;
        }
        if(actual!=4000||b.phase||b.sum)return 17;
        for(unsigned i=0;i<8000;i++)if(output[i]!=0)return 18;
        for(unsigned i=0;i<2*frames;i++)input[i]=-32768;
        if(mono31(&b,input,frames,output)!=4000)return 19;
        for(unsigned i=0;i<4000;i++)if(output[i]!=-32768)return 20;
        for(int i=0;i<12000;i++){input[2*i]=i;input[2*i+1]=-i;}
    }
    /* Check the worst valid phase for every supported source rate. */
    for (unsigned i=0;i<2048;i++)input[i]=32767;
    for (unsigned k=0;k<3;k++){
        unsigned rate=k==2?16020:(k?32040:48000);
        struct rate31 r={rate,rate-1,32767*(int)(rate-1)};
        output[512]=1234;
        unsigned n=mono31(&r,input,k==2?512:1024,output);
        if(n>512||output[512]!=1234)return 22;
        for(unsigned i=0;i<n;i++)if(output[i]!=32767)return 23;
    }
    return 0;
}
void _start(void){
    register unsigned res asm("r0")=test();
    asm volatile("svc 0"::"r"(res):"memory");
}
"""
(p/'queue31.c').write_text(src,encoding='ascii')
def run(*args):
    subprocess.run([zig,*args],cwd=p,env=env,check=True)
run('-cc1','-triple','armv7-unknown-linux-gnueabi','-target-cpu','cortex-a7','-target-feature','-neon','-target-feature','+soft-float','-target-feature','+soft-float-abi','-mfloat-abi','soft','-target-abi','aapcs-linux','-ffreestanding','-fno-builtin','-O2','-emit-obj','-o','queue31.o','queue31.c')
run('ld.lld','-m','armelf_linux_eabi','-static','-e','_start','-s','-z','noexecstack','-o','queue31','queue31.o')
raw=(p/'queue31').read_bytes()
entry,offset=struct.unpack_from('<II',raw,24)
size,count=struct.unpack_from('<HH',raw,42)
m=Uc(UC_ARCH_ARM,UC_MODE_ARM)
m.mem_map(0x10000,0x400000)
for j in range(count):
    kind,off,v,_,length,sz=struct.unpack_from('<6I',raw,offset+size*j)
    if kind==1:
        assert 0x10000<=v<=0x410000-sz
        m.mem_write(v,raw[off:off+length])
m.reg_write(UC_ARM_REG_SP,0x400000)
result=[]
def done(u,*_):
    result.append(u.reg_read(UC_ARM_REG_R0));u.emu_stop()
m.hook_add(UC_HOOK_INTR,done)
m.emu_start(entry,0,count=12000000)
assert result==[0],result
print('PASS ARM SNES + MOV buffering, short writes, blocked PCM, overflow, wrap, EOF, I/O errors, 48000/32040/16020 to mono 16 kHz')
