import sys,hashlib
from pathlib import Path
sys.path.insert(0,'tools')
from v4_usb import Board
with Board() as b:
    p=Path('runs/v4y/movie')
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    orig=hashlib.sha256(Path('runs/v4x/movie').read_bytes()).hexdigest()
    b.check('sh cat /proc/sys/kernel/random/boot_id','ed3d5a5a-c669-4b19-891a-ac266e1d51f9')
    b.check('sha256 /etc/z50-desktop/movie',orig)
    b.check('sh test ! -e /run/movie-x && test ! -e /run/movie-yp && echo READY','READY')
    b.send(p,'/run/movie-yp')
    print(b.check('sh cd /etc/z50-desktop && ! pidof movie && cp movie /run/movie-x && cp /run/movie-yp movie.yp && chmod 755 movie.yp && mv movie.yp movie && sha256sum movie',h))
    print(b.cmd('user xdotool getwindowfocus getwindowname; xdotool search --onlyvisible --name "Z50 Video"'))
