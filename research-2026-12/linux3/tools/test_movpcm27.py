"""Native Windows unit test for the pure QuickTime chunk reader. No Linux build."""
from pathlib import Path
import os, subprocess as sp, struct as s,ctypes as c
base=Path(__file__).resolve().parents[2]
out=base/'linux3/runs/live27'
os.chdir(out)
path=base/'linux4/userspace/quick/movpcm27.h'
raw=path.read_text()
unit=r"""
typedef unsigned long long size_t,uint64_t;
typedef long long int64_t;
#define NULL ((void*)0)
static unsigned long long pool[1024];
static void *allocate(size_t n,size_t s){return n*s<=sizeof(pool)?pool:NULL;}
#define calloc allocate
#define free(p) (void)(p)
static int cmp(const unsigned char *a,const void *v,int n){
 const unsigned char *b=v;for(int i=0;i<n;i++)if(a[i]!=b[i])return 1;return 0;
}
#define memcmp cmp
""" +raw[raw.index("typedef struct"):raw.index("static void stopTrack27")]+"""
__declspec(dllexport) int run(const unsigned char *p,size_t n){
 if(!parse27((atom27){p,n},0x200000000ULL))return 0;
 return track27.count==2&&track27.chunks[1].first==50&&track27.chunks[1].frames==25&&track27.chunks[1].offset==12345?1:2;
}
"""
(out/'checkmov.c').write_text(unit)
zig=base/'linux4/runs/v4/ziglang/zig.exe'
os.environ.update(TMP=str(out),TEMP=str(out),ZIG_GLOBAL_CACHE_DIR=str(out/'zig-cache'))
sp.run([zig,'-cc1','-triple','x86_64-pc-windows-msvc','-fdeclspec','-ffreestanding','-emit-obj','-O2','checkmov.c','-o','checkmov.obj'],check=True)
sp.run([zig,'lld-link','/dll','/noentry','/nodefaultlib','checkmov.obj','/out:checkmov.dll'],check=True)
lib=c.CDLL(str(out/'checkmov.dll'))
lib.run.argtypes=(c.c_char_p,c.c_size_t)
def u(*i):return s.pack('>'+'I'*len(i),*i)
def box(name,x):return u(len(x)+8)+name.encode()+x
def test(wide):
 desc=box('stsd',u(0,1,36)+b'sowt'+u(0,1,0,0,0x20010,0,48000<<16))
 st=desc+box('stsz',u(0,4,75))+box('stsc',u(0,2,1,50,1,2,25,1))
 st+=box('co64',u(0,2,1,300,0,12345)) if wide else box('stco',u(0,2,300,12345))
 raw=box('trak',box('mdia',box('hdlr',u(0,0)+b'soun')+box('minf',box('stbl',st))))
 assert lib.run(raw,len(raw))==1
 for i in range(len(raw)):assert not lib.run(raw,i)
 for bad in [raw.replace(b'sowt',b'mp4a'),raw.replace(u(0,4,75),u(0,4,76)),raw.replace(u(2,25,1),u(3,25,1))]:assert not lib.run(bad,len(bad))
 print('co64' if wide else 'stco','PCM PASS',len(raw),'truncations')
test(False)
test(True)

