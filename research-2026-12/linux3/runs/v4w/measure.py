from grab import *
import av,io
p=Path("runs/v4w")
def banks(b,name):
 code="""import mmap,zlib
raw=[]
for i in range(13):
 off=(0xb1000000+i*0xbdd800 if i<8 else 0xb9000000+(i-8)*0xbdd800)
 a=mmap.mmap(3,0x200000,flags=1,prot=1,offset=off&~4095)
 k=off&4095
 raw.append(b''.join(a[k+j*1920:k+j*1920+1920:8] for j in range(0,1080,8)))
 a.close()
open('/tmp/frame-z50.z','wb').write(zlib.compress(b''.join(raw),1))
print('frame-ready')"""
 print(b.check("sh chroot /run/z50-x/root /usr/bin/python3 -I -S -c \"exec(__import__('base64').b64decode('"+base64.b64encode(code.encode()).decode()+"'))\" 3</dev/mem","frame-ready"))
 n=int(b.cmd("sh stat -c '%s' /run/z50-x/root/tmp/frame-z50.z"))
 data=b''
 for i in range(0,n,15000):
  data+=base64.b64decode(b.cmd("sh dd if=/run/z50-x/root/tmp/frame-z50.z bs=15000 count=1 skip="+str(i//15000)+" 2>/dev/null|base64"))
 (p/(name+'.buf')).write_bytes(zlib.decompress(data))
def compare(name):
 raw=bytearray(int((p/'hd-length.txt').read_text()))
 raw[:8220000]=(p/'hd-start.bin').read_bytes()
 raw[-260000:]=(p/'hd-end.bin').read_bytes()
 ref=[]
 with av.open(io.BytesIO(raw)) as c:
  for i,f in enumerate(c.decode(video=0)):
   y=f.planes[0]
   ref.append((i,f.pict_type,np.frombuffer(y,dtype='u1').reshape(-1,y.line_size)[:1080:8,:1920:8].astype(np.int16)))
   if i==105:break
 for j,a in enumerate(np.fromfile(p/(name+'.buf'),dtype='u1').reshape(13,135,240)):
  dif,i,t=min((np.abs(a-y).mean(),i,t) for i,t,y in ref)
  print('bank',j,'best',i,'type',t,'mae %.3f'%dif,'mean %.1f'%a.mean())
if __name__=='__main__':
 name=sys.argv[1]
 if not (p/(name+'.buf')).is_file():
  with Board() as b:banks(b,name)
 compare(name)
