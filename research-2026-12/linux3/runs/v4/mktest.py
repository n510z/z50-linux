from pathlib import Path
s=Path('../v3d/arm.py').read_text()
s=s.replace('from lab import ent, qemu',"import sys\nsys.path.insert(0,'../v3d')\nfrom lab import ent, qemu")
s=s.replace('original/ZIMAGE','release/ZIMAGE').replace("folder='original' if kind=='v3c' else 'release'","folder='../v3d/release'").replace("Path('HOME95.IMG'","Path('../v3d/HOME95.IMG'").replace("'original/Z50LINUX/HOME95.IMG'","'../v3d/original/Z50LINUX/HOME95.IMG'")
s=s.replace('   echo X11-CHECK-END','''   $B od -An -N4 -tu4 "$rt/damage"
   export DISPLAY=:0 HOME=/home/desktop XDG_RUNTIME_DIR=/run/user/1000
   for app in settings files; do
       $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/quick $app --probe || exit 1
   done
   $B od -An -N4 -tu4 "$rt/damage"
   $B ps | $B grep /opt/z50/input
   echo X11-CHECK-END''')
Path('arm.py').write_text(s)
