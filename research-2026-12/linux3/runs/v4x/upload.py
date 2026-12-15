from readcam import *
name='SINTEL1080.MP4'
f=p/name
h=hashlib.sha256(f.read_bytes()).hexdigest()
assert h=='74fde294eb5e4784cf6282c9af774ef858ea68abb2b4dd1f655de6d5e06ecc15'
with Board() as b:
 b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
 b.check('sh grep " /run/z50-log " /proc/mounts','/dev/mmcblk0p1 /run/z50-log exfat rw,')
 b.check('sh test ! -e /run/z50-log/'+name+' && test ! -e /run/z50-log/.upload.tmp && echo FREE','FREE')
 print(b.cmd("sh df -k /run/z50-log"),flush=True)
 b.send(f,'/run/z50-log/'+name)
 print(b.check('sh sync && sha256sum /run/z50-log/'+name,h,60))
 print(b.check('sh /etc/z50-desktop/movie -movie -probe -file /run/z50-log/'+name,'segment 0:432'))
 print(b.check('user test -r /media/Card/'+name+' && echo READABLE','READABLE'))
 print('MOTION-PASS')
