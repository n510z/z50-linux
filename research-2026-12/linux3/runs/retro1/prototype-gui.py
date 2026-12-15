"""Retro launcher. The packer prepends config.py and pad.py."""
import hashlib, signal, subprocess, tempfile, tarfile, io, shutil, ctypes as C
from pathlib import Path
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk, GLib, Gdk, Pango

CARD=Path('/media/Card')
ROM=CARD/'ROMS'
RUNTIME=Path('/run/user/1000')
PACK=CARD/'RETRO'/'PLAYER.TGZ'
SAVE=Path.home()/'.local/share/z50-retro'
MARK=RUNTIME/'retro-active'
LOG=RUNTIME/'retro.log'
TITLES=['Dendy · NES','Sega MD','Super Nintendo']

def unpack(folder):
    with PACK.open('rb') as f:data=f.read(8388609)
    if len(data)>8388608 or hashlib.sha256(data).hexdigest()!=PACKAGE_HASH:
        raise ValueError('Проверьте RETRO/PLAYER.TGZ')
    with tarfile.open(fileobj=io.BytesIO(data),mode='r|gz') as ar:
        for m in ar:
            if not m.isfile() or m.name.startswith('/') or '..' in Path(m.name).parts:
                raise ValueError('Ошибка архива')
            dst=folder/m.name
            dst.parent.mkdir(exist_ok=True)
            with dst.open('xb') as f:shutil.copyfileobj(ar.extractfile(m),f,131072)
    (folder/'mednafen').chmod(0o700)

class Focus:
    # The XTest FIFO is shared with the desktop. Only send new presses
    # when the focused window belongs to our own Mednafen process.
    def __init__(self):
        x=self.x=C.CDLL('libX11.so.6')
        x.XOpenDisplay.restype=C.c_void_p
        self.d=C.c_void_p(x.XOpenDisplay(None))
        if not self.d:raise RuntimeError('X display')
        # A disappearing game window can race XGetWindowProperty.
        self._ignore=C.CFUNCTYPE(C.c_int,C.c_void_p,C.c_void_p)(lambda d,err:0)
        x.XSetErrorHandler(self._ignore)
        self.prop=x.XInternAtom(self.d,b'_NET_WM_PID',0)
        self.sent=set()
        self.pipe=os.open(RUNTIME/'pointer',os.O_WRONLY|os.O_NONBLOCK)
    def owned(self,pid):
        w=C.c_ulong()
        revert=C.c_int()
        x=self.x
        x.XGetInputFocus(self.d,C.byref(w),C.byref(revert))
        if w.value<=1:return False
        atom,n,tail=C.c_ulong(),C.c_ulong(),C.c_ulong()
        fmt=C.c_int()
        ptr=C.POINTER(C.c_ulong)()
        status=x.XGetWindowProperty(self.d,w,self.prop,0,1,0,6,C.byref(atom),C.byref(fmt),
                                    C.byref(n),C.byref(tail),C.byref(ptr))
        try:return status==0 and fmt.value==32 and n.value==1 and ptr[0]==pid
        finally:
            if ptr:x.XFree(ptr)
    def keys(self,codes):
        diff=[(k,0) for k in self.sent-codes]+[(k,1) for k in codes-self.sent]
        if diff:
            os.write(self.pipe,''.join('key %d %d\n'%d for d in diff).encode())
            self.sent=set(codes)

class Retro(Gtk.Window):
    def __init__(self):
        super().__init__(title='Z50 Retro')
        self.set_default_size(600,350)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(10)
        self.pad=Pad()
        self.focus=Focus()
        self.game=None
        self.folder=None
        self.was=set()
        self.next_open=self.next_focus=0
        self.exit_at=None
        self.index=0
        self.enabled=False
        self.ready=False
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=7)
        self.add(box)
        def line():
            b=Gtk.Box(spacing=5,homogeneous=True)
            box.pack_start(b,False,False,0)
            return b
        def button(row,name,fn):
            b=Gtk.Button(label=name)
            b.set_size_request(-1,43)
            b.connect('clicked',fn)
            row.pack_start(b,True,True,0)
            return b
        row=line()
        self.tabs=[button(row,t,lambda _,i=i:self.show_system(i)) for i,t in enumerate(TITLES)]
        self.status=Gtk.Label(xalign=0)
        self.status.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
        box.pack_start(self.status,False,False,0)
        scroll=Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        self.list=Gtk.ListBox()
        self.list.set_activate_on_single_click(False)
        self.list.connect('row-activated',lambda *_:self.play())
        scroll.add(self.list)
        self.list.set_adjustment(scroll.get_vadjustment())
        box.pack_start(scroll,True,True,0)
        row=line()
        self.profile=button(row,'8BitDo · Auto',self.mode)
        self.run=button(row,'Играть  ·  A',lambda *_:self.play())
        button(row,'Закрыть',lambda *_:self.close())
        self.info=Gtk.Label(label='Крестовина — выбор       A — запуск       Select + Start — выход из игры')
        box.pack_start(self.info,False,False,0)
        self.connect('delete-event',self.quit_app)
        self.connect('destroy',lambda *_:Gtk.main_quit())
        self.show_system(0)
        self.show_all()
        MARK.touch()
        GLib.timeout_add(16,self.tick)
    def mode(self,*_):
        modes=['Auto','D','X']
        self.pad.profile=modes[(modes.index(self.pad.profile)+1)%3]
        self.profile.set_label('8BitDo · '+self.pad.profile)
    def show_system(self,i):
        self.index=i%3
        self.system=list(SYSTEMS)[self.index]
        for j,t in enumerate(self.tabs):t.set_label(('●  ' if self.index==j else '')+TITLES[j])
        for r in self.list.get_children():self.list.remove(r)
        folder=ROM/self.system
        try:self.paths=sorted((p for p in folder.iterdir() if p.suffix.lower() in SYSTEMS[self.system][2] and p.is_file()),key=lambda p:p.name.lower())
        except OSError:self.paths=[]
        for p in self.paths:
            label=Gtk.Label(label=p.name,xalign=0)
            label.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
            label.set_size_request(-1,42)
            self.list.add(label)
        self.list.show_all()
        if self.paths:self.list.select_row(self.list.get_row_at_index(0))
        self.run.set_sensitive(bool(self.paths))
        self.status.set_text('ROMS/'+self.system+'    ·    '+('Файлов %d'%len(self.paths) if self.paths else 'Добавьте на карту '+', '.join(SYSTEMS[self.system][2])))
    def play(self):
        row=self.list.get_selected_row()
        if self.game or not row or not self.get_sensitive():return
        self.rom=self.paths[row.get_index()]
        self.status.set_text('Открываю '+self.rom.name)
        self.set_sensitive(False)
        GLib.timeout_add(60,self.start)
    def start(self):
        try:
            if not self.ready:
                self.folder=Path(tempfile.mkdtemp(prefix='retro-',dir=RUNTIME/'cache'))
                unpack(self.folder)
                self.ready=True
            SAVE.mkdir(parents=True,exist_ok=True)
            env=dict(os.environ,LD_LIBRARY_PATH=str(self.folder/'lib'),MEDNAFEN_HOME=str(SAVE),
                     SDL_VIDEODRIVER='x11',SDL_RENDER_DRIVER='software',SDL_AUDIODRIVER='dummy')
            with LOG.open('wb') as log:
                self.game=subprocess.Popen([str(self.folder/'mednafen'),*options(self.system),str(self.rom)],
                    cwd=SAVE,env=env,stdout=log,stderr=subprocess.STDOUT)
            self.hide()
        except Exception as e:
            self.status.set_text(str(e))
            if not self.ready:self.cleanup()
        self.set_sensitive(True)
        return False
    def cleanup(self):
        if self.folder:shutil.rmtree(self.folder,ignore_errors=True)
        self.folder=None
        self.ready=False
    def quit_app(self,*_):
        if self.game:
            self.game.terminate()
            return True
        return False
    def tick(self):
        now=time.monotonic()
        if self.pad.fd is None and now>=self.next_open:
            self.next_open=now+1
            try:self.pad.connect()
            except OSError:pass
        pressed=self.pad.poll() if self.pad.fd is not None else set()
        new=pressed-self.was
        self.was=pressed
        if self.game:
            rc=self.game.poll()
            if rc is not None:
                self.focus.keys(set())
                self.status.set_text('Выберите игру' if rc==0 else 'Ошибка запуска. Журнал — /run/user/1000/retro.log')
                self.game=None
                self.exit_at=None
                self.enabled=False
                self.show_all()
                self.present()
                return True
            if now>=self.next_focus or new:
                self.next_focus=now+.15
                self.enabled=self.focus.owned(self.game.pid)
            codes={KEYS[k][1] for k in pressed} if self.enabled else set()
            if {'select','start'}<=pressed:
                if self.exit_at is None:self.exit_at=now+.65
                codes={9} if now>=self.exit_at and self.enabled else set()
            else:self.exit_at=None
            self.focus.keys(codes)
        elif self.is_active() and self.get_sensitive():
            text=('8BitDo '+self.pad.mode+'  ·  '+(' + '.join(sorted(pressed)) or 'Подключён') if self.pad.fd is not None else '8BitDo — Apps → Bluetooth')
            text+='     |     Select + Start — выход из игры'
            if self.info.get_text()!=text:self.info.set_text(text)
            if 'left' in new or 'right' in new:self.show_system(self.index+(1 if 'right' in new else -1))
            row=self.list.get_selected_row()
            if row and ('up' in new or 'down' in new):
                row=self.list.get_row_at_index((row.get_index()+(1 if 'down' in new else -1))%len(self.paths))
                self.list.select_row(row)
                row.grab_focus()
            if 'start' in new or 'a' in new:self.play()
            if 'b' in new:self.close()
        return True

if __name__=='__main__':
    lock=(RUNTIME/'retro.lock').open('a')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:raise SystemExit(0)
    app=Retro()
    try:Gtk.main()
    finally:
        app.focus.keys(set())
        app.pad.close()
        MARK.unlink(missing_ok=True)
        app.cleanup()
