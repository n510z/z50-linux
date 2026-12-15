from bank import *
with Board() as b:
 print(b.cmd("sh dmesg|grep -E 'codec close|timeout|movie.stop'|tail -6;ps|grep '[m]ovie -movie'"))
 assert not b.cmd('sh pidof movie || true')
 b.check('sh test ! -e /run/proxy-y.mp4 && echo CLEAR','CLEAR')
 b.send(p/'DSC_0001-HD.MP4','/run/proxy-y.mp4')
 t=b.cmd('sh /etc/z50-desktop/movie -movie -seek 6007 -frames 193 -file /run/proxy-y.mp4 2>&1')
 print(t,flush=True)
 assert 'outputs=13' in t
 sample(b,'hdproxy')
compare('hdproxy',p/'DSC_0001-HD.MP4',180,193)
