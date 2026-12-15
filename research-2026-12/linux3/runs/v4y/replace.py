from bank import *
old='d3ee2b3b0afcdeebe189bbcea9a58a4db0af7919976d6b9c948b23ddc656973f'
new='5afd19b4e494e977c5f3f64a7e00152f61c8e5924e30b0e5a2254cb399e9267b'
assert hashlib.sha256(Path('runs/v4x/SINTEL-A1080.MP4').read_bytes()).hexdigest()==old
assert hashlib.sha256((p/'SINTEL1080.MP4').read_bytes()).hexdigest()==new
assert (p/'compare.txt').read_text().count('MAE YUV [0. 0. 0.]')==13
f='/run/z50-log/DCIM/SINTEL1080.MP4'
with Board() as b:
 b.check('sh cat /sys/block/mmcblk0/device/name','SR64G')
 b.check('sha256 '+f,old)
 b.check('sha256 /run/motion12.mp4',new)
 b.check('sh ! pidof movie && ! pidof media && test ! -e '+f+'.new && echo FREE','FREE')
 print(b.check('sh cp /run/motion12.mp4 '+f+'.new && sync && sha256sum '+f+'.new',new))
 print(b.check('sh mv '+f+'.new '+f+' && sync && sha256sum '+f,new))
 print(b.check('user /opt/z50/movie -movie -probe -file /media/Card/DCIM/SINTEL1080.MP4','segment 0:432'))
 print(b.cmd("sh tail -8 /run/touch-y.log; ps|grep -E '^ *[0-9]* *0 */init panel-touch'"))
 print('CLIP-Y-PASS')
