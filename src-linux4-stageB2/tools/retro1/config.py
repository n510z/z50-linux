"""Generate explicit SDL2 scancodes for the Linux X11 input bridge."""
# (SDL2 scancode, Xorg evdev keycode)
KEYS={'up':(82,111),'down':(81,116),'left':(80,113),'right':(79,114),
      'a':(27,53),'b':(29,52),'x':(22,39),'y':(4,38),'l':(20,24),'r':(26,25),
      'select':(43,23),'start':(40,36)}
SYSTEMS={'NES':('nes','gamepad',('.nes',)), 'SEGA':('md','gamepad6',('.md','.gen','.bin')),
         'SNES':('snes_faust','gamepad',('.sfc','.smc'))}
def options(system):
    module,pad,_=SYSTEMS[system]
    keys=dict(up='up',down='down',left='left',right='right',start='start')
    if system=='SEGA':
        keys.update(a='y',b='b',c='a',x='l',y='x',z='r',mode='select')
    else:
        keys.update(a='a',b='b',select='select')
        if system=='SNES':
            keys.update(x='x',y='y',l='l',r='r')
    args=['-force_module',module,'-video.driver','softfb','-video.fs','1','-'+module+'.stretch','aspect','-video.blit_timesync','0','-video.frameskip','1',
          '-sound','0','-'+module+'.videoip','0','-'+module+'.xscale','1.5',
          '-'+module+'.yscale','1.5','-'+module+'.input.port1',pad]
    if system=="SNES":
        # The LCD worker scales the centered native frame once at presentation.
        args[args.index("-snes_faust.stretch")+1]="0"
        args+=["-snes_faust.renderer","mt","-snes_faust.correct_aspect","0",
               "-snes_faust.xscalefs","1","-snes_faust.yscalefs","1"]
    for button,k in keys.items():
        args+=['-'+module+'.input.port1.'+pad+'.'+button,'keyboard 0x0 '+str(KEYS[k][0])]
    return args
