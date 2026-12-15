from pathlib import Path
import shutil
root=Path('initrd-src')
bak=Path('runs/v4/src-v3d')
bak.mkdir(exist_ok=True)
def change(name,a,b):
 p=root/name
 if not (bak/name).exists():shutil.copyfile(p,bak/name)
 s=p.read_text('utf8')
 assert s.count(a)==1,(name,a)
 p.write_text(s.replace(a,b),encoding='utf8',newline='\n')
change('pointer_motion.go','direction, remainder [2]int','scale int // percent, zero selects the default\n\tdirection, remainder [2]int')
change('pointer_motion.go','if dir[0] != 0 && dir[1] != 0 {','if m.scale == 60 || m.scale == 135 {\n\t\tspeed = speed * m.scale / 100\n\t}\n\tif dir[0] != 0 && dir[1] != 0 {')
change('main_linux.go','func gui() {','''// Read only one byte on a fresh press. The unprivileged desktop owns the path.
func pointerScale(path string) int {
    fd,err:=syscall.Open(path,syscall.O_RDONLY|syscall.O_NONBLOCK|syscall.O_NOFOLLOW|syscall.O_CLOEXEC,0)
    if err!=nil { return 100 }
    defer syscall.Close(fd)
    var st syscall.Stat_t
    if syscall.Fstat(fd,&st)!=nil || st.Mode&syscall.S_IFMT!=syscall.S_IFREG || st.Size!=1 {return 100}
    var v [1]byte
    if n,err:=syscall.Read(fd,v[:]); n==1 && err==nil {
        if v[0]=='0' {return 60}
        if v[0]=='2' {return 135}
    }
    return 100
}

func gui() {''')
change('main_linux.go','if e.path == "exmcu" {\n\t\t\t\t\t\tfor i, button','if e.path == "exmcu" {\n\t\t\t\t\t\tif e.value == 1 && frame != nil { motion.scale=pointerScale(xRuntime+"/pointer-speed") }\n\t\t\t\t\t\tfor i, button')
change('poll_pause.go','// touchPause picks','''// Idle MCU sampling only. Preserve the original timing for a press, release,
// radio exchange, power sequence or the first second after a key change.
func mcuPause(active,quiet bool,next,now time.Time) time.Duration {
    if active || !quiet {return pollPause(active,next,now)}
    const limit=10*time.Millisecond
    if next.IsZero() || next.Sub(now)>=limit {return limit}
    if next.After(now){return next.Sub(now)}
    return pollActiveDelay
}

// touchPause picks''')
change('exmcu_linux.go','const backlightGPIO = 0x04282024','''const backlightGPIO = 0x04282024
    fastUntil:=time.Now().Add(2*time.Second)
    var loops,invalid,timeouts,reprobes,slow int
    nextStats:=time.Now().Add(10*time.Second)''')
change('exmcu_linux.go','time.Sleep(pollPause(active, next, time.Now()))','''before:=time.Now()
        quiet:=previousKeys==0 && before.After(fastUntil) && modeDeadline.IsZero() && releaseAt.IsZero() && consecutiveFails==0
        time.Sleep(mcuPause(active,quiet,next,before))
        loops++
        if before.After(nextStats) && !active {
            nextStats=before.Add(10*time.Second)
            stats:=fmt.Sprintf("loops=%d rx=%d invalid=%d timeouts=%d reprobes=%d slow2ms=%d\\\\n",loops,attempts,invalid,timeouts,reprobes,slow)
            _=os.WriteFile("/run/exmcu.stats",[]byte(stats),0644)
        }'''.replace('\\\\n','\\n'))
change('exmcu_linux.go','valid := complete && validMCUFrame(frame[:])','''valid := complete && validMCUFrame(frame[:])
        if !newExchange {reprobes++}
        if !complete {timeouts++}
        if !valid {invalid++}
        if time.Since(pendingAt)>2*time.Millisecond {slow++}''')
change('exmcu_linux.go','lastKeyFrame = time.Now()','lastKeyFrame = time.Now()\n\t\t\t\tif keys!=0 || previousKeys!=0 {fastUntil=lastKeyFrame.Add(time.Second)}')
change('recovery_linux_test.go','func TestHomeErrorFlag','''func TestV4TimingAndSpeed(t *testing.T){
    now:=time.Now()
    for _,c:=range []struct{busy,quiet bool;timer,want time.Duration}{
        {false,true,50*time.Millisecond,10*time.Millisecond},{true,true,time.Second,pollActiveDelay},
        {false,true,2*time.Millisecond,2*time.Millisecond},{false,false,time.Second,pollIdleDelay},
        {false,true,-time.Second,pollActiveDelay},
    }{
        if got:=mcuPause(c.busy,c.quiet,now.Add(c.timer),now);got!=c.want{t.Fatal(c,got)}
    }
    path:=filepath.Join(t.TempDir(),"speed")
    for k,v:=range map[string]int{"0":60,"1":100,"2":135,"9":100,"20":100}{
        if err:=os.WriteFile(path,[]byte(k),0600);err!=nil||pointerScale(path)!=v{t.Fatal(k,err)}
    }
    h:=map[string][2]int{"button":{1,0}}
    var prev int
    for _,s:=range []int{60,100,135}{
        m:=pointerMotion{scale:s}
        x,_:=m.step(h,50*time.Millisecond)
        if x<=prev{t.Fatal(s,x)}
        prev=x
    }
}

func TestHomeErrorFlag''')
ps=Path('tools/build_v3d.ps1').read_text()
ps=ps.replace("(Join-Path $lab 'tests.arm')","(Join-Path $root 'runs/v4/tests.arm')").replace("    python -B (Join-Path $PSScriptRoot 'build_v3d.py')","    if ($CompileOnly) { return }\n    python -B (Join-Path $PSScriptRoot 'build_v4.py')").replace('param([string]', 'param([switch]$CompileOnly,[string]').replace('Candidate in $lab','Candidate in $root\\runs\\v4')
Path('tools/build_v4.ps1').write_text(ps)
