from lab import *
f=Path('../v4/libs.tar')
with f.open('wb') as w:w.truncate(12000000//512*512)
run("v4-libs",'''mkdir /s
mount -t squashfs /dev/vda /s || { unsquashfs -d /s -f /dev/vda 'usr/lib/arm-linux-gnueabi/lib*.so*' 'lib/arm-linux-gnueabi/*'; }
cd /s
find usr -name libX11.so\* -o -name libc.so.6
ls usr/lib/arm-linux-gnueabi | grep -E 'Xft|X11|libc.so|Xdamage|Xtst|libXrender'
cd usr/lib/arm-linux-gnueabi
tar -chf /dev/vdb libc.so.6 libX11.so.6 libXdamage.so.1 libXtst.so.6 libXft.so.2 ld-linux.so.3 libXrender.so.1''',[('DESK3D.SFS','on'),(str(f),'off')])
