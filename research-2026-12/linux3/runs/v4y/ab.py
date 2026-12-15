import sys,time,hashlib
from pathlib import Path
sys.path.insert(0,'tools')
from v4_usb import Board
p=Path("runs/v4y")
with Board() as b:
 m=p/'movie'
 h=hashlib.sha256(m.read_bytes()).hexdigest()
 v='/run/mv-'+h[:9]
 if h not in b.cmd("sha256 "+v):
  b.send(m,v)
 b.check('sh chmod 755 '+v+' && echo OK','OK')
 for kind in sys.argv[1:]:
  assert not b.cmd("sh pidof movie || true")
  dest='/run/ab-'+kind+'.log'
  test='0001' if kind=='hd' else '0003'
  c=('Z50_NOQUEUE=1 ' if kind=='base' else '')+'setsid '+v+' -movie -show -frames 300 -file /run/z50-log/DCIM/100NZ_50/DSC_'+test+'.MOV'
  b.check('sh '+c+' </dev/null >'+dest+' 2>&1 & echo START','START')
  for i in range(45):
   time.sleep(1)
   s=b.cmd('sh tail -5 '+dest)
   if 'DISPLAY' in s or any(k in s for k in ('TIMEOUT','FAILED','BUSY','FORMAT','LIMIT','panic:')):break
  s=b.cmd('sh cat '+dest)
  (p/('ab-'+kind+'.txt')).write_text(s)
  print(kind,[l for l in s.splitlines() if l.startswith(('DISPLAY','outputs','segment','shown','MATRIX'))],s[-165:],flush=True)
  assert 'DISPLAY' in s and 'outputs=' in s
