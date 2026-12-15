"""Read existing USB counters only. LCD and emulation use independent 5s windows."""
from pathlib import Path
import re
d=Path(__file__).resolve().parent.parent/'live28'
def read(name):
 rows=[]
 for block in re.split(r'(?m)^(?=\d+\.\d+ \d+\.\d+\s*$)',(d/name).read_text(encoding="utf8")):
  lines=block.splitlines()
  if not lines or not re.match(r'^\d',lines[0]):continue
  a={'t':float(lines[0].split()[0])}
  for line in lines:
   if line.startswith(('SNES ms=','stage=retro.lcd')):
    a.update({k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',line)})
   elif line.startswith(('cpu0','cpu1')):
    n,*v=line.split();v=list(map(int,v));a[n]=(sum(v)-v[3]-v[4],sum(v))
   elif re.match(r'^\d+ \(',line):
    _,n,u,s,*v=line.split();a[n]=int(u)+int(s)
    if n=='(snes25)' and len(v)>2:a['major']=int(v[2])
   elif 'nonvoluntary_ctxt_switches' in line:a['switch']=int(line.split()[-1])
   if 'frames' in a and 'scans' in a and name.endswith('quiet.txt'):break
  if 'frames' in a and 'scans' in a:rows.append(a)
 return rows
def stats(seq):
 def total(n):return sum(x[n] for x in seq)
 def rate(n,t='ms'):return total(n)*1000/total(t)
 if not seq:return
 print(len(seq),'ticks %.2f fps %.2f LCD %.2f late %.2f%% maxgap %d busy %d'%(rate('frames'),rate('displayed'),rate('direct','elapsed_ms'),100*total('late')/total('frames'),max(x['max_gap_ms'] for x in seq),total('busy')))
for name in ['playercpu.txt','post/game.txt','post/quiet.txt']:
 print(name)
 seq=read(name)
 print('time changed scans ticks fps late maxgap CPU0 CPU1 game init mcu usb X retro preempt/s')
 for i,b in enumerate(seq):
  a=seq[max(i-1,0)];dt=b['t']-a['t']
  print(round(b['t'],2),b['changed'],b['scans'],round(b['frames']*1e3/b['ms'],1),round(b['displayed']*1e3/b['ms'],1),b['late'],b['max_gap_ms'],*[round(100*(b[n][0]-a[n][0])/(b[n][1]-a[n][1])) for n in ['cpu0','cpu1'] if n in a and n in b and dt],*[round((b[n]-a[n])/dt,1) for n in ['(snes25)','(init)','(exe)','(z50usbpoll)','(Xvfb)','(retro)','switch'] if dt and n in a and n in b])
 print('all');stats(seq)
 print('motion >=80%');stats([x for x in seq if x['changed']>=.8*x['scans']])
 a,b=seq[0],seq[-1]
 dt=b['t']-a['t']
 if dt:print('all %.2fs'%dt,{n:round((b[n]-a[n])/dt,2) for n in a if n in b and n.startswith(('(','switch','major'))},[round(100*(b[n][0]-a[n][0])/(b[n][1]-a[n][1]),2) for n in ['cpu0','cpu1'] if n in a and n in b])
