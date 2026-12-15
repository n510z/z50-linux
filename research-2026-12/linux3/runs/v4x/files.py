from readcam import *
import time, gzip
from build_v4 import records
def unpack(folder):return {n:b for n,h,b in records(gzip.decompress(Path(folder+'/INITRD.GZ').read_bytes()))}
a,c=unpack('runs/v4w/release'),unpack('runs/v4x/release')
changed={n for n in c if a.get(n)!=c[n]}
print(sorted(changed))
assert changed=={'init','etc/z50-desktop/apps-manifest','etc/z50-desktop/media'} and a.keys()==c.keys()
with Board() as b:
 for f in ['quick','keys','reader','input']:
  b.check('sha256 /run/z50-x/root/opt/z50/'+f,hashlib.sha256(c['etc/z50-desktop/'+f]).hexdigest())
 for app,title in [('settings','Settings'),('files','Files')]:
  assert not b.cmd("user xdotool search --onlyvisible --name '^Quick ' || true")
  print(b.cmd('user setsid /opt/z50/quick '+app+' </dev/null >/tmp/v4x-ui.log 2>&1 &'),flush=True)
  time.sleep(2)
  def focused():return b.cmd('user xdotool getwindowfocus getwindowname')=='Quick '+title
  assert focused()
  if app=='files':
   b.cmd("user xdotool key F5")
   time.sleep(2)
   assert focused()
  b.check("user test \"$(xdotool getwindowfocus getwindowname)\" = 'Quick "+title+"' && xdotool key Escape && echo CLOSE","CLOSE")
  time.sleep(1)
  assert not b.cmd("user xdotool search --onlyvisible --name '^Quick ' || true")
  print(app,'CLOSE-PASS',flush=True)
 print("LIVE-FILES-PASS")
