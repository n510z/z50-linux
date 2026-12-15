from pathlib import Path
import sys,av,hashlib,json
r=Path('Z:/proshivka/линукс')
sys.path.insert(0,str(r/'kernel'))
from test_h264_power_usb import verify_sequence
d=r/'out/h264-stock-trace/stock-run07'
ref=json.loads((d/'HC06TEST.JSON').read_text())
rows=['completed=8']
types=[]
with av.open(str(d/'HC06TEST.264'),format='h264') as c:
 for n,f in enumerate(c.decode(video=0),1):
    y,u,v=f.planes
    assert (f.width,f.height)==(3840,2160)
    coords=list(zip((256,960,1920,3072),(256,640,1080,1600)))
    def strip(p,x,h,l):
        offset=h*p.line_size+x
        return memoryview(p)[offset:offset+l].tobytes()
    yy=b''.join(strip(y,x,h,16) for x,h in coords)
    uv=b''.join(bytes(t for pair in zip(strip(u,x//2,h//2,8),strip(v,x//2,h//2,8)) for t in pair) for x,h in coords)
    rows.append(f'{n} {n%3} {n*10000} '+(yy+uv).hex())
    types.append(av.video.frame.PictureType(f.pict_type).name)
def check(records):
 return verify_sequence('\n'.join(records),ref)
assert len(check(rows))==8
for variant in (rows[:-1],[*rows[:2],rows[2][:-2]+'ff',*rows[3:]], [*rows[:2],rows[2].replace('20000','10000',1),*rows[3:]], [*rows[:2],rows[2][:rows[2].rfind(' ')+1]+rows[1].split()[-1],*rows[3:]]):
 try:check(variant)
 except ValueError:pass
 else:raise AssertionError('invalid series passed')
print('PASS: software-decoded Nikon fixture matched all eight independent sample hashes, types:',types)
print('PASS: verifier rejected partial sequence, corruption, duplicate time, and repeated pixels')
