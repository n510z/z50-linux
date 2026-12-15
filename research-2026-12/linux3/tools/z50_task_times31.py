import sys,time,struct,json
from pathlib import Path
sys.path.insert(0,'linux3/tools')
from z50_audio_board30 import WpdCamera,DebugClient,d,get
import argparse
p=argparse.ArgumentParser()
p.add_argument('tag')
p.add_argument('--seconds',type=int,default=10)
p.add_argument('--hot',action='store_true')
p.add_argument('--wait',action='store_true')
args=p.parse_args()
names=dict(json.loads(x) for x in (d/'tasks31.jsonl').read_text().splitlines())
names[1]='SLog'
with (d/(args.tag+'.json')).open('x',encoding='utf8') as f,WpdCamera(require_vid='vid_04b0&pid_0444') as cam:
 c=DebugClient(cam)
 assert c.probe()['build']=='S70R'
 c.allow_playback_mode()
 def words(a):return struct.unpack('<4I',c.words(a))
 table=words(0xc18fff98)[0]
 assert table==0xc2a58008 and c.words(table+216*59+0xcc)[:6]==b'AUCTRL'
 def tick():
  a,b,x,y=words(0xc18fffe8)
  assert a==1
  return x+2**32*y
 def meta():
  mode=words(0xc1808b50)[0]>>8&255
  r=words(0xc1d4954c+32)
  return [tick(),mode,r[1]]
 phases=[]
 def snapshot():
  a=tick();out=[]
  for k in range(256):
   if args.hot and k not in {5,6,7,8,13,14,40,43,48,49,58,59,60,61,62,63,64,75,76,141,143,144,148,149,152,153,178,180,181,182,184,185,186,187,193,194,200,201,202,210,250}:
    out.append([0,0]);continue
   if k%32==0: phases.append(meta())
   x=words(table+216*k+0xa8)
   out.append([x[1],x[2]])
  b=tick();print('scan',b-a,'ms',flush=True)
  return [a,b,out]
 if args.wait:
  deadline=time.monotonic()+110
  while time.monotonic()<deadline:
   m=meta()
   if m[1]==3:break
   time.sleep(.25)
  else:raise SystemExit('no playback')
 start=meta();print('start',start,flush=True)
 first=snapshot()
 while tick()-first[0]<1000*args.seconds:
  phases.append(meta())
  time.sleep(.3)
 last=snapshot()
 end=meta()
 print('end',end,flush=True)
 json.dump(dict(hot=args.hot,tcb=hex(table),first=first,last=last,start=start,end=end,phases=phases),f)
elapsed=(last[0]+last[1]-first[0]-first[1])/2
diff={names.get(k,str(k)):sum((b-a)%2**32 for a,b in zip(x,y)) for k,(x,y) in enumerate(zip(first[2],last[2]))}
print('modes', {m:sum(r[1]==m for r in phases) for m in set(r[1] for r in phases)},'duration',elapsed,'total',sum(diff.values()),'ms, single core %',round(100*sum(diff.values())/elapsed,2))
print(sorted(diff.items(),key=lambda x:-x[1])[:25])
print({n:diff[n] for n in ('AUCTRL','AUCODEC','AUBUFF','AAC_CDC','AUDIOAPL','AUDAPMVR','H264DINT','MOV_CDC','MPAP_M','MPAP_V')})
