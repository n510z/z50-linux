from bank import *
clip=p/'SINTEL1080.MP4'
h=hashlib.sha256(clip.read_bytes()).hexdigest()
assert h=='5afd19b4e494e977c5f3f64a7e00152f61c8e5924e30b0e5a2254cb399e9267b'
with Board() as b:
 b.check('sh cat /proc/sys/kernel/random/boot_id','ed3d5a5a-c669-4b19-891a-ac266e1d51f9')
 b.send(clip,'/run/motion12.mp4')
 b.check('sha256 /run/motion12.mp4',h)
 assert not b.cmd('sh pidof movie || true')
 t=b.cmd('sh /etc/z50-desktop/movie -movie -seek 12050 -frames 336 -file /run/motion12.mp4 2>&1; grep h264 /proc/interrupts; tail -5 /run/touch-y.log')
 print(t,flush=True)
 assert 'outputs=48' in t
 sample(b,'motion12')
compare('motion12',clip,288,336)
