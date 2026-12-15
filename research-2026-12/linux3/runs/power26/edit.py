from pathlib import Path
w=Path('runs/power26')
src=Path('../linux4/initrd-src')
def start(n):
 global p,s
 p=src/n
 s=(w/(p.name+'.25')).read_text()
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
def sub(a,b,new):
 global s
 i=s.index(a); j=s.index(b,i)
 s=s[:i]+new+s[j:]
def save():p.write_text(s,newline='\n')
start('exmcu_linux.go')
change('powerLog := diag','powerLog := diag\n var cardTrace *os.File')
change('defer pf.Close()','defer pf.Close()\n cardTrace=pf')
change('var versionSeen bool','var firmware string')
sub('var modeDeadline, releaseAt, observeAt time.Time','// This transport',r'''var power powerSequence
 var restorePin func()
 var dark, ping bool
 control:=os.NewFile(3,"power-supervisor")
 if control!=nil {defer control.Close()}
 var result chan bool
 var blocked bool
 abort:=func(reason string){
     fmt.Fprintf(powerLog,"z50: off26 abort step=%d reason=%s\n",power.step,reason)
     if restorePin!=nil{restorePin();restorePin=nil}
     if dark{
         if err:=m.write(backlightGPIO,0x00020002);err!=nil{fmt.Fprintln(diag,"backlight restore:",err)}
         dark=false
     }
     if power.safe && control!=nil {_,_=control.Write([]byte{'F'})}
     power=powerSequence{}
 }
 ''')
change('btBusy || restorePin != nil','btBusy || power.step!=idlePower')
change('earliestTime(modeDeadline, releaseAt, observeAt, nextRadioCheck)','earliestTime(power.due,power.deadline,nextRadioCheck)')
change('modeDeadline.IsZero() && releaseAt.IsZero()', 'power.step==idlePower')
sub('if !modeDeadline.IsZero() && time.Now().After(modeDeadline)', '// A status frame', r'''now := time.Now()
        // Drain a pending RX first. A queued ON or a new mode response
        // always takes priority over off transitions on the other channel.
        canSend:=read32(gpio,off)&0x200!=0 && read32(tx[txBase:],0x3c)==0 &&
            (pending || read32(gpio,off)&0x400==0)
        if power.step!=idlePower && !now.Before(power.deadline){
            if power.step==draining{blocked=true}
            abort("timeout")
        }
        if power.step==beginDrain {
            // Last persistent write from this process. PID 1 terminates
            // card users, closes boot logging and verifies the RO remount.
            fmt.Fprintln(powerLog,"z50: off26 mode acknowledged, closing stores")
            powerLog=diag
            var err error
            if cardTrace!=nil{
               err=cardTrace.Sync()
               if e:=cardTrace.Close();err==nil{err=e}
               cardTrace=nil
            }
            if err!=nil || control==nil {
                blocked=true
                abort("power log close or supervisor missing")
            }else{
                power.enter(draining,now,0)
                power.deadline=now.Add(30*time.Second)
                result=make(chan bool,1)
                go func(done chan bool){
                    var ack [1]byte
                    _,e:=control.Write([]byte{'S'})
                    if e==nil{_,e=io.ReadFull(control,ack[:])}
                    done<- e==nil && ack[0]=='R'
                }(result)
            }
        }
        if power.step==draining{
           select{
           case ok:=<-result:
              result=nil
              if !power.drained(now,ok){
                 if ok{_,_=control.Write([]byte{'F'})}
                 abort("storage not ready or lever returned")
              }else{fmt.Fprintln(diag,"z50: off26 stores closed, SD read-only")}
           default:
           }
        }
        if canSend && power.step!=idlePower && !now.Before(power.due) {
            usb:=""
            if power.step==sendOffMode {
                if restorePin==nil{restorePin=stockOffPin(&m,powerLog)}
                usb=read(cameraUDC+"/state")
            }
            if q,ok:=power.request(now,firmware,usb,lever.on);ok{
                if power.step==sendRailOff{
                    if err:=m.write(backlightGPIO,0x00020000);err==nil{dark=true}
                }
                if err:=sendMCURequest(tx[txBase:],gpio,off,q);err!=nil{
                    abort(err.Error())
                }else{
                    power.sent(time.Now())
                    fmt.Fprintf(powerLog,"z50: off26 shifted cmd=%02x arg=%d step=%d\n",q[8],q[12],power.step)
                    if q[8]==10{ping=false}
                }
                canSend=false
            }
        }
        if ping && canSend && power.step!=sendRailOff && power.step!=watchRails {
            ping=false
            if err:=sendMCURequest(tx[txBase:],gpio,off,cameraHealthReply());err!=nil{
                fmt.Fprintln(diag,"health reply:",err)
            }
        }
        if power.step==idlePower {
        ''')
change('ready := read32(gpio, off)&0x400 != 0','}\nready := read32(gpio, off)&0x400 != 0')
sub('if version, ok := cameraVersionReply(frame[:]);','if !leverReported {',r'''if version, ok := cameraVersionReply(frame[:]); ok && valid && frame[252]==1 && frame[253]==1 {
                firmware=version
                fmt.Fprintf(diag,"MCU version reply: %s\n",version)
            }
            if cameraHealthPing(frame[:]) {ping=true}
            power.acknowledge(frame[:],time.Now())
            if valid && frame[0]==2 && frame[1]==2 && frame[252]==1 && frame[253]==1 && binary.LittleEndian.Uint16(frame[2:4])==121 && frame[8]==1 && frame[12]<=1 {
                if frame[12]==1 && power.step!=idlePower {
                    if power.step==draining{power.cancelled=true}else{abort("lever returned ON")}
                }
                ''')
sub('if lever.turnedOff(frame[12]) {','if keys, ok := decodeCameraButtons',r'''if lever.turnedOff(frame[12]) && !blocked && power.step==idlePower{
                    power.start(time.Now())
                    fmt.Fprintf(powerLog,"z50: off26 ON -> OFF, MCU=%s\n",firmware)
                }
            }
            ''')
change('cmd := exec.Command("/proc/self/exe", "exmcu-rx")',r'''cmd := exec.Command("/proc/self/exe", "exmcu-rx")
    pair,err:=syscall.Socketpair(syscall.AF_UNIX,syscall.SOCK_SEQPACKET|syscall.SOCK_CLOEXEC,0)
    if err!=nil{log.Print("power channel: ",err);return}
    parent:=os.NewFile(uintptr(pair[0]),"power-parent")
    child:=os.NewFile(uintptr(pair[1]),"power-child")
    defer child.Close()
    defer parent.Close()
    cmd.ExtraFiles=[]*os.File{child}''')
change('defer func() {\n\t\tch <- event{path: "exmcu", gone: true}',r'''child.Close()
    go powerSupervisor(parent)
    defer func() {
        ch <- event{path: "exmcu", gone: true}''')
save()
start('main_linux.go')
change('j := startJournal()','j := startJournal()\n powerJournal=j')
change('var messageAt time.Time','var messageAt time.Time\n var lastPower uint32')
change('var cameraVector [2]int','''if state:=powerScreen.Load();state!=0 && s!=nil && s.camera!=nil{
       if lastPower!=state || s.videoVisible{
           drawPowerScreen(s,state)
           lastPower=state
       }
       setTick(100*time.Millisecond)
       continue
    }
    var cameraVector [2]int''')
save()
start('xdesktop_linux.go')
change('out, err := cmd.CombinedOutput()\n\tif err != nil {\n\t\treturn fmt.Errorf("mount desktop:', '''powerGate.Lock()
    if powerScreen.Load()!=0 {powerGate.Unlock();return fmt.Errorf("shutdown started")}
    out, err := cmd.CombinedOutput()
    powerGate.Unlock()
    if err != nil {
        return fmt.Errorf("mount desktop:''')
change('if err := cmd.Start(); err != nil {\n\t\treturn err\n\t}\n\t// Background SHA','''powerGate.Lock()
    if powerScreen.Load()!=0 {powerGate.Unlock();return fmt.Errorf("shutdown started")}
    startErr:=cmd.Start()
    powerGate.Unlock()
    if startErr!=nil{return startErr}
    // Background SHA''')
change('if !hasOwner() {','''if !hasOwner() {
        powerGate.Lock()
        defer powerGate.Unlock()
        if powerScreen.Load()!=0{return fmt.Errorf("shutdown started")}''')
save()
