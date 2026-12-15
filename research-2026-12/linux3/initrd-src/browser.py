"""Z50 GTK browser. All navigation and script execution happen in WebKit."""
import json
import os
import socket
import subprocess
import threading
import time
import weakref
from pathlib import Path
from urllib.parse import urlsplit, quote_plus

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk

HOME = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width">
<style>body{font:20px sans-serif;margin:30px;color:#203045}button,a{font:inherit;padding:8px}button{margin-right:12px}</style>
<title>Z50 Browser</title><h2>Z50 Browser</h2><p>Search Google or enter a web address.</p>
<button id=test>Test JavaScript</button><output id=result>Ready</output>
<script>let clicks=0;document.getElementById('test').addEventListener('click',()=>{document.getElementById('result').textContent='JavaScript OK · '+(++clicks)})</script>
<p><a href="https://www.google.com/">Google</a> <a href="https://m.youtube.com/">YouTube</a> <a href="https://example.org/">Open example.org</a></p></html>"""


def button(box, label, action):
    widget = Gtk.Button(label=label)
    widget.set_size_request(54, 48)
    widget.connect("clicked", lambda *_: action())
    box.pack_start(widget, False, False, 0)
    return widget


class Browser(Gtk.Window):
    def __init__(self, deferred=False, resident=False):
        super().__init__(title="Browser")
        self.set_default_size(700, 360)
        self.view = None
        self.pending_uri = None
        self.load_error = False
        container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.page_box = container
        self.add(container)
        bar = Gtk.Box(spacing=4)
        container.pack_start(bar, False, False, 0)
        self.back = button(bar, "‹", lambda: self.view.go_back())
        self.forward = button(bar, "›", lambda: self.view.go_forward())
        self.address = Gtk.Entry()
        self.address.set_width_chars(16)
        self.address.set_placeholder_text("Google / https://")
        self.address.connect("activate", self.navigate)
        bar.pack_start(self.address, True, True, 0)
        button(bar, "Go", lambda: self.navigate(self.address))
        self.reload = button(bar, "↻", lambda: self.view.reload())
        button(bar, "Keys", lambda: subprocess.Popen(["/opt/z50/keys"]))
        self.status = Gtk.Label(xalign=0)
        self.status.set_ellipsize(3)
        footer = Gtk.Box(spacing=4)
        container.pack_end(footer, False, False, 0)
        footer.pack_start(self.status, True, True, 4)
        for direction, label in ((-1, "↑"), (1, "↓")):
            control = Gtk.Button(label=label)
            control.set_size_request(72, 36)
            control.set_can_focus(False)
            control.connect("clicked", self.page_step, direction)
            footer.pack_start(control, False, False, 0)
        self.status.set_text("Запуск WebKit…")
        if not resident:
            self.connect("destroy", Gtk.main_quit)
        for control in (self.back, self.forward, self.reload):
            control.set_sensitive(False)
        if deferred:
            self.engine_idle = 0
            self.connect("map", self.queue_engine)
            self.connect("destroy", self.cancel_engine)
        else:
            self.start_engine()

    def page_step(self, _, direction):
        if self.view:
            script = "window.scrollBy(0, Math.round(innerHeight * 0.82) * %d)" % direction
            self.view.evaluate_javascript(script, -1, None, None, None, None, None)

    def queue_engine(self, *_):
        if self.view is None and not self.engine_idle:
            self.engine_idle = GLib.idle_add(self.start_engine)

    def cancel_engine(self, *_):
        if self.engine_idle:
            GLib.source_remove(self.engine_idle)
            self.engine_idle = 0

    def start_engine(self):
        self.engine_idle = 0
        if self.view is not None:
            return False
        gi.require_version("WebKit2", "4.1")
        from gi.repository import WebKit2
        context = WebKit2.WebContext.get_default()
        if not context.get_sandbox_enabled():
            context.set_sandbox_enabled(True)
        self.view = WebKit2.WebView.new_with_context(context)
        settings = self.view.get_settings()
        settings.set_enable_javascript(True)
        settings.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)
        self.page_box.pack_start(self.view, True, True, 0)
        self.view.connect("notify::uri", self.uri_changed)
        self.view.connect("load-failed", self.failed)
        self.view.connect("load-failed-with-tls-errors", self.tls_failed)
        self.view.connect("web-process-terminated", lambda _, why: self.status.set_text("Page process stopped. Reload to retry."))
        self.view.connect("load-changed", self.loaded)
        self.view.connect("notify::estimated-load-progress",self.progress)
        self.view.show()
        for control in (self.back, self.forward, self.reload):
            control.set_sensitive(True)
        if self.pending_uri is None:
            self.view.load_html(HOME, "about:blank")
        else:
            self.view.load_uri(self.pending_uri)
            self.pending_uri = None
        return False

    def navigate(self, entry):
        value = entry.get_text().strip()
        if not value:
            return
        if "://" not in value:
            if value.lower() in ("google", "google.com", "www.google.com"):
                value = "https://www.google.com/"
            elif any(c.isspace() for c in value) or ("." not in value and ":" not in value and value != "localhost"):
                value = "https://www.google.com/search?q=" + quote_plus(value)
            else:
                value = "https://" + value
        try:
            parts = urlsplit(value)
            if parts.scheme not in ("https", "http") or not parts.hostname:
                raise ValueError()
        except ValueError:
            self.status.set_text("Enter an HTTP or HTTPS address.")
            return
        self.status.set_text("Загрузка…")
        if self.view is None:
            self.pending_uri = value
        else:
            self.view.load_uri(value)

    def uri_changed(self, *_):
        uri = self.view.get_uri() or ""
        self.address.set_text("" if uri == "about:blank" else uri)

    def progress(self, view, *_):
        if not self.load_error and view.is_loading():
            self.status.set_text("Загрузка · %d%%" % (100 * view.get_estimated_load_progress()))

    def loaded(self, view, stage):
        from gi.repository import WebKit2
        if stage == WebKit2.LoadEvent.STARTED:
            self.load_error = False
            self.status.set_text("Загрузка…")
        elif stage == WebKit2.LoadEvent.FINISHED and not self.load_error:
            self.status.set_text(view.get_title() or "Ready")

    def failed(self, view, stage, uri, error):
        self.load_error = True
        self.status.set_text(error.message if Path("/etc/resolv.conf").exists() else "Нет DNS. Откройте Apps → Wi-Fi и подключитесь к сети.")
        return False

    def tls_failed(self, *_):
        self.load_error = True
        self.status.set_text("Certificate verification failed. Check the camera clock and network.")
        return True


def wifi():
    import wifi_profile as profile
    saved = profile.load()
    window = Gtk.Window(title="Wi-Fi")
    window.set_default_size(590, 295)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
    box.set_border_width(8)
    window.add(box)
    networks = Gtk.ComboBoxText.new_with_entry()
    networks.set_size_request(-1, 48)
    networks.get_child().set_placeholder_text("Network name (SSID)")
    box.pack_start(networks, False, False, 0)
    password = Gtk.Entry()
    password.set_size_request(-1, 48)
    password.set_placeholder_text("WPA2 password")
    password.set_visibility(False)
    box.pack_start(password, False, False, 0)
    remember = Gtk.CheckButton(label="Запомнить сеть на карте")
    remember.set_active(True)
    box.pack_start(remember, False, False, 0)
    status = Gtk.Label(xalign=0)
    status.set_line_wrap(True)
    def forget():
        try:
            profile.PROFILE.unlink(missing_ok=True)
            saved.clear()
            status.set_text("Сеть забыта")
        except OSError:
            status.set_text("Не удалось удалить профиль")
    bar = Gtk.Box(spacing=5)
    box.pack_start(bar, False, False, 0)
    box.pack_start(status, True, True, 0)

    def request(action):
        args = {"action": action}
        if action == "join":
            args.update(ssid=networks.get_child().get_text(), password=password.get_text())
            if networks.get_active() >= 0 and networks.get_model()[networks.get_active()][0] == args["ssid"]:
                args["networkid"] = networks.get_active_id()
            if not args["password"] and saved and args.get("networkid")==saved["networkid"]:
                args.update(saved)
            password.set_text("")
        persist = remember.get_active()
        bar.set_sensitive(False)
        status.set_text("Scanning…" if action == "scan" else "Connecting…")

        def done(reply):
            bar.set_sensitive(True)
            if "networks" in reply:
                current = networks.get_child().get_text()
                networks.remove_all()
                for key, ssid in zip(reply.get("ids") or [], reply["networks"]):
                    networks.append(key, ssid)
                if current:
                    networks.get_child().set_text(current)
                elif reply["networks"]:
                    if not saved or not networks.set_active_id(saved["networkid"]):
                        networks.set_active(0)
                    else:
                        password.set_placeholder_text("Ключ сохранён · Connect")
            status.set_text(reply.get("message", ""))
            return False

        def worker():
            try:
                reply = profile.send(args)
                if action=="join" and reply.get("message","").startswith("Wi-Fi connected"):
                    try:
                        if persist:
                            profile.save(args)
                            saved.update(profile.load())
                            reply["message"] = "Подключено · Сеть сохранена"
                        elif saved and saved["networkid"]==args.get("networkid"):
                            profile.PROFILE.unlink(missing_ok=True)
                            saved.clear()
                    except (OSError, ValueError):
                        reply["message"] = "Подключено · Не удалось сохранить настройки"
            except (OSError, ValueError) as exc:
                reply = {"message": str(exc)}
            GLib.idle_add(done, reply)

        threading.Thread(target=worker, daemon=True).start()

    button(bar, "Scan", lambda: request("scan"))
    button(bar, "Connect", lambda: request("join"))
    button(bar, "Забыть", forget)
    button(bar, "Keys", lambda: subprocess.Popen(["/opt/z50/keys"]))
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    request("scan")
    return window


def resident_browser():
    # launch.sh serializes ownership and queues a request even while this
    # process is importing GTK. Closing a window destroys its page and audio.
    request = Path(os.environ["XDG_RUNTIME_DIR"]) / "browser.open"
    monitor = Gio.File.new_for_path(str(request)).monitor_file(Gio.FileMonitorFlags.NONE, None)
    window = None

    def closed(*_):
        nonlocal window
        window = None

    def prepare():
        new = Browser(deferred=True, resident=True)
        new.connect("destroy", closed)
        return new

    def pending(*_):
        nonlocal window
        try:
            request.unlink()
        except FileNotFoundError:
            return
        if window is None:
            window = prepare()
        window.maximize()
        window.show_all()
        window.present()

    monitor.connect("changed", pending)
    window = prepare()
    pending()
    # WebKit initialization blocks the GTK main loop on the camera. Build
    # the first local page while the desktop is idle, before an address is
    # entered. Do not reopen a window that the user has already closed.
    first_window = weakref.ref(window)
    def warm_engine():
        if window is None or window is not first_window() or window.get_mapped() or window.view is not None:
            return False
        for marker in ("last-input", "last-launch"):
            try:
                age = time.time() - (request.parent / marker).stat().st_mtime
            except FileNotFoundError:
                continue
            if 0 <= age < 3:
                return True
        with open("/proc/meminfo") as mem:
            available = next((int(line.split()[1]) for line in mem
                              if line.startswith("MemAvailable:")), 0)
        if available >= 512 * 1024:
            window.start_engine()
        return False
    GLib.timeout_add_seconds(3, warm_engine)
    Gtk.main()


if __name__ == "__main__":
    import sys
    if "--resident" in sys.argv:
        resident_browser()
        sys.exit(0)
    if "--wifi" in sys.argv:
        window = wifi()
    else:
        window = Browser(deferred=True)
        if len(sys.argv)==3 and sys.argv[1]=='--page' and sys.argv[2]:
            window.address.set_text(sys.argv[2])
            window.navigate(window.address)
        window.show_all()
        window.maximize()
    Gtk.main()
