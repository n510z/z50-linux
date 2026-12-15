from grab import *
with Board() as b:
 code="""import mmap,zlib
a=mmap.mmap(3,0x300000,flags=1,prot=1,offset=0xb9000000)
raw=a[:1920*1080:4]+b''.join(a[0x1fe000+i*1920:0x1fe000+i*1920+1920] for i in range(0,540,4))
open('/tmp/frame-z50.z','wb').write(zlib.compress(raw,1))
print('frame-ready')"""
 print(b.check("sh chroot /run/z50-x/root /usr/bin/python3 -I -S -c \"exec(__import__('base64').b64decode('"+base64.b64encode(code.encode()).decode()+"'))\" 3</dev/mem","frame-ready"))
 n=int(b.cmd("sh stat -c '%s' /run/z50-x/root/tmp/frame-z50.z"))
 data=b''
 for i in range(0,n,15000):
  data+=base64.b64decode(b.cmd("sh dd if=/run/z50-x/root/tmp/frame-z50.z bs=15000 count=1 skip="+str(i//15000)+" 2>/dev/null|base64"))
 raw=zlib.decompress(data)
 Path('runs/v4w/bank.raw').write_bytes(raw)
 y=np.frombuffer(raw[:518400],dtype='u1').reshape(1080,480)[::4]
 uv=np.frombuffer(raw[518400:],dtype='u1').reshape(135,960,2)[:,::4].repeat(2,0).repeat(2,1)
 Image.fromarray(np.dstack((y,uv)),'YCbCr').convert("RGB").save('runs/v4w/bank.png')
