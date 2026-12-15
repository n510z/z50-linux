import os,sys,struct
fd=os.open('/run/user/1000/pointer',os.O_WRONLY|os.O_NONBLOCK)
down=False
taps=0
try:
 while True:
  buf=sys.stdin.buffer.read(5)
  if len(buf)!=5: break
  state,x,y=struct.unpack('<BHH',buf)
  if state and x<720 and y<480:
   if down and (x-px)**2+(y-py)**2<16:continue
   msg=f'move {x} {y}\n'
   if not down:msg+='touch 1 1\n'
   os.write(fd,msg.encode())
   px,py=x,y
   down=True
  elif down:
   os.write(fd,b'button 1 0\n')
   down=False
   taps+=1
   if taps<=6:print('tap',taps,flush=True)
finally:
 if down:os.write(fd,b'button 1 0\n')
 os.close(fd)
