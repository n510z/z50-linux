from measure import *
import hashlib
source=(p/'hd-start.bin').read_bytes()
sps=bytes.fromhex('6764002aac56c0780227e59b808080a000007d20003a981080')
pps=bytes.fromhex('68ce1f2c')
sc=b'\0\0\0\1'
def pack(s):
 s=s.rstrip('0')
 s+='0'*(-len(s)%8)
 return int(s,2).to_bytes(len(s)//8,'big')
def flat(sps):
 # High profile, SPS id 0, 4:2:0, depth 8, no explicit matrices.
 assert sps[4]==0xac
 # delta_scale 8 -> 000010000, -16 -> 00000100001; rest inherit last=16.
 one='1'+'000010000'+'00000100001'
 return sps[:4]+pack('10101101'+one+'00'+one+'00'+one*2+''.join(f'{x:08b}' for x in sps[5:]))
def part(s,pic=pps):
 pos=655376
 data=sc+s+sc+pic
 for i in range(12):
  for j in range(2):
   n=int.from_bytes(source[pos:pos+4],'big');pos+=4
   assert source[pos]&31 in (1,5,9)
   data+=sc+source[pos:pos+n]
   pos+=n
 return data
def test(name,data):
 (p/(name+'.264')).write_bytes(data)
 with av.open(io.BytesIO(data),format="h264") as c:
  ref=[]
  for i,f in enumerate(c.decode(video=0)):
   y=f.planes[0]
   t=np.frombuffer(y,dtype='u1').reshape(-1,y.line_size)[:1080:8,:1920:8].astype(np.int16)
   ref.append(t)
   if f.pict_type==1:
    a=np.fromfile(p/'hd12.buf',dtype='u1').reshape(13,135,240)[0]
    print(name,len(data),i,'vs HW',abs(a-t).mean(),(a==t).mean(),hashlib.sha256(bytes(y)).hexdigest()[:16],flush=True)
 return np.stack(ref)
if __name__=='__main__':
 ref=test('orig',part(sps))
 jvt=test('jvt',part(sps[:4]+b'\xad\x00'+sps[5:]))
 alt=test('flat',part(flat(sps)))
 assert np.array_equal(alt,ref)
 print(flat(sps).hex())
