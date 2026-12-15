"""Measure a browser launch and GTK's first reply on the camera's X display."""
import argparse
import ctypes as c
import os
import subprocess
import time


class Message(c.Structure):
    _fields_ = [("type", c.c_int), ("serial", c.c_ulong), ("send", c.c_int),
                ("display", c.c_void_p), ("window", c.c_ulong), ("atom", c.c_ulong),
                ("format", c.c_int), ("data", c.c_long * 5)]


class Event(c.Union):
    _fields_ = [("msg", Message), ("pad", c.c_long * 24)]


def main(close):
    x = c.CDLL("libX11.so.6")
    x.XOpenDisplay.restype = c.c_void_p
    d = c.c_void_p(x.XOpenDisplay(None))
    if not d.value:
        raise RuntimeError("X display unavailable")
    root = c.c_ulong(x.XDefaultRootWindow(d))
    x.XSelectInput(d, root, c.c_long(1 << 19))
    x.XSync(d, 0)

    def atom(name):
        return x.XInternAtom(d, name.encode(), 0)

    def protocol(wid, op):
        ev = Event()
        msg = ev.msg
        msg.type, msg.display, msg.window, msg.atom, msg.format = 33, d.value, wid, atom("WM_PROTOCOLS"), 32
        msg.data[0], msg.data[1], msg.data[2] = atom(op), int(time.monotonic()*1000) & 0x7fffffff, wid
        x.XSendEvent(d, c.c_ulong(wid), 0, c.c_long(0), c.byref(ev))
        x.XFlush(d)
        return msg.data[1]

    if close:
        protocol(close, "WM_DELETE_WINDOW")
        return
    start = time.monotonic()
    with open(os.path.join(os.environ["XDG_RUNTIME_DIR"], "pointer"), "w") as pipe:
        pipe.write("open web 0\n")
    deadline = start + 120
    while time.monotonic() < deadline:
        result = subprocess.run(["xdotool", "getactivewindow", "getwindowname"],
                                capture_output=True, text=True)
        if result.stdout.strip() == "Browser":
            break
        time.sleep(.1)
    else:
        raise RuntimeError("No active browser")
    wid = int(subprocess.check_output(["xdotool", "getactivewindow"]))
    active = time.monotonic() - start
    token = protocol(wid, "_NET_WM_PING")
    op, ev = atom("_NET_WM_PING"), Event()
    while time.monotonic() < deadline:
        while x.XCheckTypedWindowEvent(d, root, 33, c.byref(ev)):
            if tuple(ev.msg.data[:3]) == (op, token, wid):
                print(f"window={wid} active={active:.3f}s GTK_reply={time.monotonic()-start:.3f}s")
                return
        time.sleep(.02)
    raise RuntimeError(f"window={wid} active={active:.3f}s, no GTK reply")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--close", type=int, help="send WM_DELETE_WINDOW to the test window")
    main(parser.parse_args().close)
