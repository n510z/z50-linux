"""Compare real Z50 playback metadata with stock C2.60 code in Unicorn.
No USB, no SoC pages, no DMA engine. The source pointer is a dummy value.
"""
from z50_audio_trace30 import *
from statistics import median

def cadence(rows):
    groups=[]
    prev=None
    for x in rows:
        if x['mode']!=3 or x['halt']:
            prev=None
            continue
        if prev is None:
            groups.append([])
        elif x['idx']!=prev['idx']:
            assert x['idx']==(prev['idx']+1)%x['slots']
            groups[-1].append((x['t'],x['idx']))
        prev=x
    periods=[]
    for group in groups:
        for (a,i),(b,j) in zip(group,group[4:]):
            assert i==j
            periods.append((b-a)/4)
    return dict(changes=[len(g) for g in groups],full_wraps_overlapping=len(periods),
                period_median=median(periods),period_min=min(periods),period_max=max(periods))

def trace():
    rows=[json.loads(x) for x in (d/'ring-225524.jsonl').read_text().splitlines()]
    active=[x for x in rows if x['mode']==3]
    keys='bytes slots initial loop threshold chan target halt kind'.split()
    assert len({tuple(x[k] for k in keys) for x in active})==1
    info={k:active[0][k] for k in keys}
    assert list(info.values())==[96096,4,0,1,24024,'0xc1805a18','0x2c080104',0,1]
    u=uc()
    u.mem_map(0x10173000,4096,UC_PROT_READ|UC_PROT_EXEC)
    u.mem_map(0x100da000,4096,UC_PROT_READ|UC_PROT_EXEC)
    u.mem_write(0x100da000,rom[0xba000:0xbb000])
    desc=0xc1d4954c
    handle=int(info['chan'],16)
    dest=int(info['target'],16)
    fake=0x30000000
    u.mem_write(handle,pack([0x108,0]))
    u.mem_write(desc,pack([fake,info['bytes'],info['slots'],0,1,info['threshold'],handle,dest,1,0,0,0,0,info['kind']]))
    packets=[]
    routes=[]
    starts=[]
    def ctrl(u,pc,n,ctx):
        a,b,c=[u.reg_read(i) for i in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2]]
        if pc in [0x100d8166,0x100d81ee,0x100d80c4]:
            routes.append(hex(pc))
        if pc==0x10173018:
            assert b==24
            u.mem_write(a,bytes(24))
        elif pc==0x10069ab2:
            raw=bytes(u.mem_read(b,24))
            src,dst=struct.unpack_from('<II',raw,16)
            packets.append(dict(request=raw[0],slot=(src-fake)//info['bytes'],dest=hex(dst),
                    words=struct.unpack_from('<H',raw,4)[0]+1,callback=hex(c)))
            assert (src-fake)%info['bytes']==0 and dst==dest
        elif pc==0x10069b80:starts.append(b)
        else:return
        u.reg_write(UC_ARM_REG_R0,0)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE,ctrl)
    for i in range(10):
        assert call(u,0x100daeca,desc,i%2)==0
    assert [x['slot'] for x in packets]==[0,1,2,3]*2+[0,1]
    assert [x['request'] for x in packets]==[3,4]*5
    assert all(x['words']==info['threshold'] for x in packets)
    assert routes==['0x100d8166','0x100d81ee']*5 and len(starts)==10
    result=dict(active=len(active),info=info,cadence=cadence(rows),synthetic_routes=routes,synthetic_descriptors=packets)
    (d/'ring-model30.json').write_text(json.dumps(result,indent=2))
    print(result['active'],info,result['cadence'],packets[:2])
if __name__=='__main__':trace()
