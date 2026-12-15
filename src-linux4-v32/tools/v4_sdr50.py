"""SR64G UHS-I pilot. Negotiate SDR50 at the existing 50 MHz clock first."""
from build_v4 import *
DEST=LAB/'sdr50'
def parse(b):
    magic,total,pos,st,off,ver,compat,cpu,ns,sz=struct.unpack_from('>10I',b)
    demand(magic==0xd00dfeed and total==len(b)==st+ns and pos+sz==st and total<=4096,'bad FDT')
    paths={};stack=[]
    while pos<st:
        k,=struct.unpack_from('>I',b,pos);pos+=4
        if k==1:
            end=b.index(0,pos)
            stack.append(b[pos:end].decode())
            pos=(end+4)&~3
        elif k==2:stack.pop()
        elif k==3:
            n,p=struct.unpack_from('>II',b,pos)
            key='/'.join(stack)+'/'+b[st+p:b.index(0,st+p)].decode()
            demand(key not in paths,'duplicate '+key)
            paths[key]=bytes(b[pos+8:pos+8+n])
            pos=(pos+11+n)&~3
        elif k==4:pass
        elif k==9:
            demand(not stack and pos==st,'bad end')
            return paths
        else:raise ValueError(k)
    raise ValueError('missing FDT end')
def make():
    d=bytearray((OUT/'Z50.DTB').read_bytes())
    expected=parse(d)
    mmc='/z50-sd/mmc@2a100000/'
    demand(expected[mmc+'max-frequency']==struct.pack('>I',50000000),'50 MHz baseline')
    del expected[mmc+'no-1-8-v']
    expected[mmc+'sdhci-caps-mask']=struct.pack('>II',6,0)
    key='/chosen/bootargs'
    old=expected[key];new=old[:-1]+b' z50.uhstest=1\0'
    expected[key]=new
    hdr=list(struct.unpack_from('>10I',d))
    strings=d[hdr[3]:]
    pos=d.index(old)
    demand(pos==0x100,'z50log patch offset')
    struct.pack_into('>I',d,pos-8,len(new))
    d[pos:pos+((len(old)+3)&~3)]=new+bytes(-len(new)%4)
    prop=struct.pack('>III',3,0,strings.index(b'no-1-8-v\0'))
    demand(d.count(prop)==1,'unexpected SD property')
    d=d.replace(prop,struct.pack('>IIIII',3,8,strings.index(b'sdhci-caps-mask\0'),6,0))
    extra=len(d)-hdr[1]
    for j in [1,3,9]:hdr[j]+=extra
    struct.pack_into('>10I',d,0,*hdr)
    demand(parse(d)==expected,'unintended DTB change')
    r=(OUT/'INITRD.GZ').read_bytes()
    init=next(body for n,_,body in records(gzip.decompress(r)) if n=='init')
    demand(b'stage=uhs.samples-ok' in init and b'stage=init.version v4' in init,'missing early read guard')
    package(DEST,kernel(),r,d,'v4-SDR50-50MHz-test')
    s=(OUT/'board-linux3.dts').read_text()
    (DEST/'board-linux3.dts').write_text(s.replace('no-1-8-v;', 'sdhci-caps-mask = <0x6 0>;').replace('/dev/mmcblk0p1";','/dev/mmcblk0p1 z50.uhstest=1";'))
if __name__=='__main__':make()
