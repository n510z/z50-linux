from checkquant import *
tag=sys.argv[1]
with Board() as b:
 b.send(p/(tag+'.264'),'/run/'+tag+'.264')
 print(b.cmd("sh /etc/z50-desktop/movie -w 1920 -h 1088 -frames 12 -file /run/"+tag+".264 2>&1; cat /proc/interrupts|grep h264",35))
 banks(b,tag)
compare(tag)
