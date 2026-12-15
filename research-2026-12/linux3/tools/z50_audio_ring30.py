"""S70R stream-0 metadata only. No audio payload, no MMIO or camera writes."""
from z50_audio_board30 import WpdCamera,DebugClient,get,d,time,json
from statistics import median
import sys

REC=0xc1d4954c

def analyse(rows):
    prev=None
    edges=[]
    for r in rows:
        valid=r['mode']==3 and 1<=r['bytes']<=1048576 and r['bytes']%4==0 and 2<=r['slots']<=128 and r['idx']<r['slots'] and r['halt']==0
        if not valid:
            prev=None
            continue
        if prev and (r['bytes'],r['slots'])==(prev['bytes'],prev['slots']) and r['idx']!=prev['idx']:
            step=(r['idx']-prev['idx'])%r['slots']
            elapsed=r['t']-prev['t']
            edges.append((r['t'],r['idx'],step,elapsed,r['bytes'],r['slots']))
        prev=r
    print(len(rows),'snapshots,',len(edges),'observed index changes')
    # Only report a cadence from a contiguous series of single steps.
    blocks=[];cur=[]
    for edge in edges:
        if edge[2]!=1 or cur and (edge[4:]!=cur[-1][4:] or edge[1]!=(cur[-1][1]+1)%edge[5] or edge[0]-cur[-1][0]>2):
            blocks.append(cur);cur=[]
        if edge[2]==1:cur.append(edge)
    blocks.append(cur)
    seq=max(blocks,key=len)
    if len(seq)<5:
        print('Insufficient contiguous single steps. No rate estimate.')
        return
    span=seq[-1][0]-seq[0][0]
    period=span/(len(seq)-1)
    gaps=[e[0]-b[0] for b,e in zip(seq,seq[1:])]
    print('contiguous changes',len(seq),'block bytes',seq[0][4],'slots',seq[0][5],
          'period s',round(period,5),'median s',round(median(gaps),5),
          'estimated bytes/s',round(seq[0][4]/period),'if S16 stereo frames/s',round(seq[0][4]/(4*period)))

def scan():
    rows=[]
    with WpdCamera(require_vid='vid_04b0&pid_0444') as cam:
        c=DebugClient(cam)
        if c.probe()['build']!='S70R':raise ValueError('unexpected firmware')
        c.allow_playback_mode()
        if get(c,0xc1808aa4,8)!=[6,0xc18046ec]:raise ValueError('unexpected audio bus')
        path=d/time.strftime('ring-%H%M%S.jsonl')
        print(path,flush=True)
        with path.open('x') as f:
            start=time.monotonic()
            mode=-1
            last=None
            first=None
            while time.monotonic()-start<95 and not path.with_suffix('.stop').exists():
                if len(rows)%8==0:
                    mode=get(c,0xc1808b50,4)[0]>>8&255
                    _,size,n,initial=get(c,REC,16)
                    loop,threshold,chan,target=get(c,REC+16,16)
                    _,_,halt,kind=get(c,REC+40,16)
                    if mode==3 and first is None:first=time.monotonic()
                a=time.monotonic()
                _,index,_,_=get(c,REC+32,16)
                b=time.monotonic()
                row=dict(t=round((a+b)*.5-start,5),latency=round(b-a,5),mode=mode,bytes=size,
                         slots=n,initial=initial,loop=loop,threshold=threshold,chan=hex(chan),
                         target=hex(target),halt=halt,kind=kind,idx=index)
                rows.append(row)
                f.write(json.dumps(row)+'\n');f.flush()
                sig=mode,size,n,index,halt
                if sig!=last:
                    print(row['t'],*sig,row['target'],flush=True)
                    last=sig
                if first and b-first>24:break
                time.sleep(.02)
    analyse(rows)
if __name__=='__main__':
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f:analyse([json.loads(x) for x in f])
    else:scan()
