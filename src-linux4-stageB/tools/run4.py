"""Portable Windows runner. Never opens a camera or removable drive."""
from pathlib import Path
import argparse,datetime,gzip,hashlib,json,msvcrt,os,queue,re,shutil,subprocess,sys,threading,time,zipfile
R=Path(__file__).resolve().parents[1]
K=R/'kit'
Z=R/'runs/v4z'
C=R/'work'
L=R/'logs'
os.chdir(R)
clock=time.monotonic
start=clock()
for d in (C,L,Z):d.mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(C),TMP=str(C),PYTHONUTF8="1",PYTHONIOENCODING="utf-8",GOTELEMETRY="off")
os.environ.pop("Z50_TEST_SD_FILES",None)
os.environ['Z50_VM_FILES']='1'
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
logpath=L/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.log')
log=logpath.open('w',encoding='utf8',buffering=1)
timing=C/'times.json'
try:hist=json.loads(timing.read_text(encoding='utf8')) if timing.is_file() else {}
except (ValueError,OSError):hist={}
# The first-run estimates are deliberately rough. Keep separate samples for a warm tree.
steps={'Ядро ARM':None,'Упаковка':5,'Загрузчик':75,'Перенос INITRD':15,'Тесты ARM и X11':180}
def forecast(label, elapsed, base, count, span, inc, linking):
    key=label+' (повтор)' if inc else label
    if linking is not None:
        return max(0,hist.get('link',25)-linking)
    if label=='Ядро ARM' and not inc and count>=5 and span is not None and span>=1:
        remaining=hist.get('objects',1350)-base-count
        if remaining>0:
            return span/(count-1)*remaining+hist.get('link',25)
    expected=hist.get(key,45 if inc else steps.get(label))
    return expected-elapsed if expected is not None and expected>elapsed else None
def progress(label,now,t0,remaining):
    eta=duration(remaining) if remaining and remaining>0 else 'уточняется'
    line=f'Прошло {duration(now-start)} | до конца этапа ~ {eta}'
    if remaining and label in steps:
        labels=list(steps)
        later=labels[labels.index(label)+1:]
        total=remaining+sum(hist.get(x,steps[x]) for x in later)
        line+=f' | до конца сборки с тестами ~ {duration(total)}'
    return line

def duration(seconds):
    h,n=divmod(max(0,int(seconds)),3600)
    return f'{h:02}:{n//60:02}:{n%60:02}'
def say(s):
    print(s,flush=True);print(s,file=log)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def verify_inputs():
    db=json.loads((K/'sha256.json').read_text())
    for idx,(p,h) in enumerate(db.items(),1):
        require((R/p).is_file() and sha(R/p)==h,'Неверный или неполный файл '+p)
        if idx%50==0:say(f'Проверено {idx}/{len(db)}')
    import build_v4z as b, test_v4z, test_post_v4z, capstone, keystone, unicorn
    b.verify(b.W)
    from retro1.lang27 import apps as frontends,english,russian_panel
    for app in frontends:
        english((R/'userspace/quick'/(app+'.c')).read_text(encoding='utf8'))
    for header in ('pcm27.h','movpcm27.h'):
        require((R/'userspace/quick'/header).is_file(),header)
    bt=(R/'tools/retro1/bluetooth.py').read_text(encoding='utf8')
    browser=next(data.decode() for name,_,data in b.records(gzip.decompress((b.W/'INITRD.GZ').read_bytes())) if name=='etc/z50-desktop/browser.py')
    for src in (bt,browser):
        for fn in (english,russian_panel):compile(fn(src),'desktop-panel','exec')
    from add_dtb_node import main as add_pcm
    add_pcm(b.W/'Z50.DTB',C/'check.dtb','--no-irq')
    require((C/'check.dtb').stat().st_size < 4096,'DTB > 4 KiB')
    say('LANG-27-CHECK-PASS')
    for suffix in ('','_BASE'):
        st,sp=[bytearray((b.W/(f+suffix+'.BIN')).read_bytes()) for f in ('LNXSTG','SAPP')]
        k=(b.W/'ZIMAGE').read_bytes()
        ram=(b.W/'INITRD.GZ').read_bytes()
        b.adjust(st,sp,k,ram);b.sub_sector(st,sp);b.replace_kernel(st,sp,k);b.local_restore(st,sp)
        b.check_stage(k,ram,sp,st,(b.W/'Z50.DTB').read_bytes())
    # Test the timing arithmetic with a synthetic 10s sample. Never run make in --check.
    old=hist.copy()
    try:
        hist.clear()
        assert forecast('Ядро ARM',10,256,11,10,False,None)==1108
        assert forecast('Ядро ARM',3,1350,0,None,True,None)==42
        assert forecast('Ядро ARM',3,256,2,.1,False,None) is None
        assert forecast('Ядро ARM',3,256,1,None,False,4)==21
        assert '00:23:03' in progress('Ядро ARM',start+10,start,1108)
    finally:
        hist.clear();hist.update(old)
    say('CHECK-PASS. Проверены файлы, разметка, инструменты и расчёт времени.')
def run(label,args,marker=None,kernel=False):
    say('\n'+label)
    t0=clock(); shown=t0-11
    count=base=0; first=None; inc=False; found=not marker
    link_start=None
    phase='подготовка'; tail=[]; digest=None
    out=queue.Queue()
    proc=subprocess.Popen([str(a) for a in args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
    def pump():
        for b in proc.stdout:out.put(b)
        out.put(None)
    threading.Thread(target=pump,daemon=True).start()
    try:
        while True:
            try:b=out.get(timeout=1)
            except queue.Empty:b=b''
            if b is None:break
            now=clock()
            if b:
                line=b.replace(b'\0',b'').decode('utf8','replace').strip()
                if line:
                    print(line,file=log)
                    tail=(tail+[line])[-14:]
                    if marker and marker in line:found=True
                    if line.startswith(('CPU_THREADS=','MemTotal:','CACHED=','OBJECTS=','EXTRACT','Changed ','PASS ','start ')): print(line,flush=True)
                    if line=='EXTRACT':phase='распаковка исходников'
                    if line.startswith('CACHED='):base=int(line.split('=')[1]); phase='анализ зависимостей';shown=0
                    if line.startswith('OBJECTS='):hist['objects']=int(line.split('=')[1])
                    if line.startswith('KERNEL_SHA='):digest=line.split('=')[1]
                    if line=='INCREMENTAL':inc=True;shown=0
                    if re.match(r'^(CC|AS)\s+.*\.o$',line):
                        if first is None:first=now
                        count+=1;phase=line[-72:]
                        if count in (5,20):shown=0
                    if re.match(r'^(LD\s+(?:vmlinux(?:$|\.)|\.tmp_vmlinux)|KSYM|OBJCOPY )',line):
                        phase='компоновка'
                        if link_start is None:link_start=now;shown=0
            if now-shown>=10:
                shown=now
                remaining=forecast(label,now-t0,base,count,now-first if first is not None else None,inc,now-link_start if link_start else None)
                extra=f' | {phase} | команд компиляции {count}' if kernel else ''
                say(progress(label,now,t0,remaining)+extra)
        rc=proc.wait()
        if rc or not found:
            print('\n'.join(tail))
            raise RuntimeError(f'{label}, код {rc}, см. {logpath}')
    finally:
        if proc.poll() is None:proc.terminate();proc.wait()
    elapsed=clock()-t0
    hist[label+' (повтор)' if inc else label]=elapsed
    if link_start:hist['link']=clock()-link_start
    tmp=timing.with_suffix('.tmp')
    tmp.write_text(json.dumps(hist,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(timing)
    say(f'Этап завершён за {duration(elapsed)}')
    return digest
def unpack(archive,target,accept=lambda n:True):
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            if accept(n):z.extract(n,target)
def apps(full,jobs):
    inputs=json.loads((K/'app-inputs.json').read_text())
    names=sorted(p.relative_to(R).as_posix() for f in ('initrd-src','userspace') for p in (R/f).rglob('*') if p.is_file() and p.suffix in ('.go','.h','.c','.bin','.txt','.mod'))
    if not full and inputs=={n:sha(R/n) for n in names}:
        for p in (K/'prebuilt').iterdir():
            if p.name in ['movie','media','init','tests.arm']:shutil.copyfile(p,Z/p.name)
        say('Использованы проверенные ARM-программы. Исходники совпадают.')
        return
    say('Подготовка Go и Zig')
    v=R/'runs/v4'
    (v/'cache').mkdir(exist_ok=True)
    if not (C/'sdk.done').exists():
        unpack(K/'go.zip',C)
        unpack(K/'include.zip',v)
        unpack(v/'zig.whl',v,lambda s:s=='ziglang/zig.exe' or s.startswith(('ziglang/lib/include/','ziglang/lib/libc/include/')))
        (C/'sdk.done').touch()
    run('Заголовки C',[sys.executable,'-B',v/'cc.py'])
    run('Панель плеера',[sys.executable,'-B',Z/'cc.py'])
    os.environ.update(GOOS='linux',GOARCH='arm',GOARM='7,softfloat',CGO_ENABLED='0',GOENV='off',GOTOOLCHAIN='local',GOROOT=str(C/'go'),GOPATH=str(C/'gopath'),GOCACHE=str(C/'cache'),GOMAXPROCS=str(jobs),GOTMPDIR=str(C))
    from audio31.build import overlay
    speaker_flag=overlay(R)
    for target,folder in [('movie','userspace/cmd/z50play4k'),('tests.arm','initrd-src'),('init','initrd-src')]:
        cmd=['test','-c'] if target=='tests.arm' else ['build','-ldflags=-s -w']
        if folder=='initrd-src':cmd.append(speaker_flag)
        run(target,[C/'go/bin/go.exe','-C',R/folder,*cmd,'-trimpath','-p',str(jobs),'-o',Z/target,'.'])
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--jobs',type=int,default=0)
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--full',action='store_true')
    ap.add_argument('--apps-only',action='store_true')
    a=ap.parse_args()
    say('Linux4 • Nikon Z50 • Retro 33B • '+str(logpath))
    require(0<=a.jobs<=512,'Jobs должен быть в пределах 0–512')
    verify_inputs()
    from retro1.native import extend
    import early2,early3,early4
    from retro1.snes.build import verify as check_snes
    check_snes()
    os.environ['Z50_JOBS']=str(a.jobs)
    require(sha(R/'tools/early_art.bin')=='b0ef31c5aafc429d779889f1d5688010b1a33e813a27465aad52cabff2a811e6','Нет проверенной заставки early3')
    require((R/'userspace/quick/retro.c').is_file() and (R/'tools/retro1/pad.sh').is_file(),'Нет исходников Retro')
    if a.check:
        if a.apps_only:
            require(sha(Z/'Image')=='d556cf0d63f144ff68926ea403afcbcfef91041cc28d7de88cdfe459f755a894','Проверьте Image')
            say('APPS-ONLY-CHECK-PASS')
        return
    require(R.drive and not str(R).startswith('\\\\'),'Перенесите linux4 на локальный диск NTFS основной Windows.')
    app_hashes=json.loads((K/'app-inputs.json').read_text())
    if a.full or any(not (R/p).is_file() or sha(R/p)!=v for p,v in app_hashes.items()):
        later=dict(steps);steps.clear()
        steps.update({'Ядро ARM':None,'Заголовки C':2,'Панель плеера':3,'movie':20,'tests.arm':30,'init':10})
        steps.update(later)
    steps.update({'Упаковка':5,'Ранний экран и Retro':4,'Проверка раннего INITRD':12})
    if a.apps_only:
        steps.pop('Ядро ARM',None)
        require(sha(Z/'Image')=='d556cf0d63f144ff68926ea403afcbcfef91041cc28d7de88cdfe459f755a894','Нужно исходное ядро v4z. Запустите BUILD_STAGE_B.bat')
        require(sha(Z/'kernel-linux3.config')==sha(R/'boot/kernel-linux3.config'),'Изменена конфигурация ядра. Запустите BUILD_STAGE_B.bat')
        require((Z/'System.map').is_file(),'Нет карты символов ядра')
        say('Приложения и загрузчик. Используется готовое ядро v4z, без WSL.')
    else:
        wsl=shutil.which('wsl.exe')
        require(wsl,'Включите WSL 2. Инструкция в README-RU.md.')
        require(shutil.disk_usage(R).free>8*1024**3,'Нужно минимум 8 ГиБ свободного места.')
        ident=hashlib.sha256(str(R).lower().encode()).hexdigest()[:10]
        name='Z50-Linux4-'+ident
        install=C/'wsl'
        say('Отдельный дистрибутив WSL 2 '+name)
        distros=subprocess.run([wsl,'--list','--quiet'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT).stdout.replace(b'\0',b'').decode('utf8','ignore').splitlines()
        if name not in [x.strip() for x in distros]:
            require(not (install/'ext4.vhdx').exists(),'Обнаружен существующий диск WSL. Не перезаписываю. См. README-RU.md.')
            install.mkdir(exist_ok=True)
            try:run('Импорт среды WSL 2',[wsl,'--import',name,install,K/'compiler.tar.gz','--version','2'])
            except RuntimeError:
                say('Для импорта требуется WSL 2 и аппаратная виртуализация. См. README-RU.md.');raise
        require((install/'ext4.vhdx').is_file(),'Путь диска WSL не совпадает с проектом.')
        kernel=[wsl,'-d',name,'-u','root','--cd',R,'--exec','/bin/sh','tools/kernel4.sh',str(a.jobs)]
        h=run('Ядро ARM',kernel,'KERNEL_OK',True)
        require(h and sha(Z/'Image.part')==h,'Ошибка передачи ядра')
        require(sha(Z/'.config.part')==sha(R/'boot/kernel-linux3.config'),'Конфигурация ядра изменилась')
        for f,t in [('Image','Image'),('.config','kernel-linux3.config'),('System.map','System.map'),('z50_h264_linux3.o','driver.o'),('z50_pcm_dma.o','z50_pcm_dma.o')]:
            (Z/(f+'.part')).replace(Z/t)
        require(b'nikon,z50-pcm-dma' in (Z/'Image').read_bytes() and b' z50pcm_probe' in (Z/'System.map').read_bytes(),'Ядро собрано без драйвера PCM')
        require(128*65536 < (Z/'Image').stat().st_size <= 129*65536,'Размер ядра не подходит для загрузчика')
    apps(True,a.jobs or os.cpu_count() or 1)
    run('Retro ARM',[sys.executable,'-B','tools/retro1/cc.py'],'RETRO-ARM-PASS')
    run('Очередь звука SNES и MOV',[sys.executable,'-B','tools/audio31/test_queue33a.py'],'PASS ARM SNES')
    for case in range(6):
        run('Проверка PCM33B '+str(case),[sys.executable,'-B','tools/audio31/test_dma.py',Z/'speaker31',str(case)],('SUITE-PASS ' if case<2 else 'EXTRA-PASS ')+str(case))
    for label,script,params,ok in [
        ('Упаковка','tools/build_v4z.py',[],'ZIMAGE'),
        ('Загрузчик','tools/test_v4z.py',['runs/v4z/release'],'BOOT-Z-PASS'),
        ('Перенос INITRD','tools/test_v4x_initrd.py',['runs/v4z/release'],'INITRD-X-PASS'),
        ('Тесты ARM и X11','runs/v4z/smoke.py',[],'PASS click-z')]:
        run(label,[sys.executable,'-B','-u',script,*params],ok)
    import build_v4z as b
    b.verify_z(Z/'release')
    dest=((C/'simulation-only') if a.apps_only else (R/'output'))/logpath.stem
    dest.mkdir(parents=True)
    for f in (Z/'release').iterdir():
        if f.is_file():shutil.copyfile(f,dest/f.name)
    b.verify_z(dest)
    run('Ранний экран и Retro',[sys.executable,'-B','tools/export_retro.py',dest],'RETRO-EXPORT-PASS')
    run('Проверка раннего INITRD',[sys.executable,'-B','tools/test_early2_initrd.py',dest],'EARLY2-INITRD-PASS')
    b.verify_z(dest)
    (dest/'SHA256.txt').write_text(''.join(sha(f)+'  '+f.relative_to(dest).as_posix()+'\n' for f in sorted(dest.rglob('*')) if f.is_file()),encoding='ascii')
    if a.apps_only:
        say('SIMULATION-PASS • Проверка со старым ядром. На карту не копировать.')
        return
    from stage_b_export import finalize
    say('STAGE-B-PASS • '+str(finalize(dest)))
    say('ГОТОВО за '+duration(clock()-start)+' • '+str(dest))
if __name__=='__main__':
    try:
        with (C/'lock').open('a+b') as lock:
            lock.seek(0)
            try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            except OSError:raise RuntimeError('Другая сборка уже запущена.')
            main()
    except (Exception,KeyboardInterrupt) as err:
        import traceback
        traceback.print_exc(file=log)
        say('Остановка. '+str(err)+'\nЖурнал '+str(logpath))
        sys.exit(1)
