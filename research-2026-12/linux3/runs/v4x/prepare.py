from readcam import *
file=p/'SINTEL-A1080.MP4'
old='74fde294eb5e4784cf6282c9af774ef858ea68abb2b4dd1f655de6d5e06ecc15'
new=hashlib.sha256(file.read_bytes()).hexdigest()
assert new=='d3ee2b3b0afcdeebe189bbcea9a58a4db0af7919976d6b9c948b23ddc656973f'
root='/run/z50-log/DCIM/'
dest=root+'SINTEL1080.MP4'
with Board() as b:
 b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
 b.check('sha256 '+dest,old)
 b.check('sh test ! -e '+root+'.upload.tmp && ! pidof movie && echo FREE','FREE')
 b.send(p/'movie','/run/player-v4x')
 print(b.check("sh chmod 755 /run/player-v4x && /run/player-v4x -movie -probe -file /run/z50-log/DCIM/100NZ_50/DSC_0001.MOV",'segment 0:600'))
 b.send(file,dest)
 print(b.check("sh sync && sha256sum "+dest,new,60),flush=True)
 print(b.check("sh /run/player-v4x -movie -probe -file "+dest,'segment 0:432'),flush=True)
 print(b.cmd("user /opt/z50/movie -color -frames 6 -file /media/Card/DCIM/SINTEL1080.MP4 | wc -c",40))
 print('CLIP-X')
