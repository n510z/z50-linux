from bank import *
src=Path('runs/v4y/source.mov')
dest=Path('runs/v4y/DSC_0001-HD.MP4')
h=hashlib.sha256(src.read_bytes()).hexdigest()
v=hashlib.sha256(dest.read_bytes()).hexdigest()
d='/run/z50-log/Z50CACHE/'
with Board() as b:
 b.check('sha256 /run/proxy-y.mp4',v)
 b.check('sha256 /run/z50-log/DCIM/100NZ_50/DSC_0001.MOV',h,60)
 b.check('sh test ! -e '+d+' && mkdir '+d+' && echo OK','OK')
 t=d+h+'.mp4'
 b.check('sh cp /run/proxy-y.mp4 '+t+'.tmp && sync && echo SYNC','SYNC',60)
 b.check('sha256 '+t+'.tmp',v)
 print(b.check('sh mv '+t+'.tmp '+t+' && sync && sha256sum '+t,v,60))
