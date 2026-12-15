"""Deliver camera pointer events to the local X display without polling."""
import ctypes as c
import mmap
import os
from pathlib import Path
import select
import struct
import sys

x11 = c.CDLL("libX11.so.6")
xtst = c.CDLL("libXtst.so.6")
x11.XOpenDisplay.restype = c.c_void_p
display = c.c_void_p(x11.XOpenDisplay(None))
if not display:
    sys.exit("could not open the desktop display")
x11.XPending.restype = c.c_int
x11.XPending.argtypes = [c.c_void_p]
x11.XConnectionNumber.restype = c.c_int
x11.XConnectionNumber.argtypes = [c.c_void_p]

# Damage file: u32 head at 0 (number of the last record, 0 = empty), then a
# ring of RING records of 16 bytes at 4+16*k, k = (seq-1) % RING:
# u32 seq, u16 x, u16 y, u16 w, u16 h, u16 pad, u16 pad, little-endian.
RING = 255
# XDamageReportDeltaRectangles: one event per damaged rectangle, each reported
# once. NonEmpty (the level the old counter used) names the whole screen on
# every report, and BoundingBox merges distant changes into one large rect.
DELTA_RECTANGLES = 1


def damage_setup():
    # The damage handle lives on the main (injector) connection: on this
    # Xvfb a second connection never made its fd readable again after the
    # events XSync swallowed during setup, so a select on it starved.
    d = display
    damage = c.CDLL("libXdamage.so.1")
    event_base, error_base = c.c_int(), c.c_int()
    if not damage.XDamageQueryExtension(d, c.byref(event_base), c.byref(error_base)):
        return None
    major, minor = c.c_int(), c.c_int()
    if not damage.XDamageQueryVersion(d, c.byref(major), c.byref(minor)):
        return None
    x11.XDefaultRootWindow.restype = c.c_ulong
    root = c.c_ulong(x11.XDefaultRootWindow(d))
    damage.XDamageCreate.restype = c.c_ulong
    handle = c.c_ulong(damage.XDamageCreate(d, root, DELTA_RECTANGLES))
    x11.XSync(d, 0)
    runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    f = (runtime / "damage.tmp").open("w+b")
    f.truncate(4 + 16 * RING)
    ring = mmap.mmap(f.fileno(), 4 + 16 * RING)
    (runtime / "damage.tmp").replace(runtime / "damage")
    # XDamageNotifyEvent of libXdamage 1.1 on 32-bit ARM (long = 4 bytes),
    # byte offsets: type@0 serial@4 send_event@8 display@12 drawable@16
    # damage@20 level@24 more@28 timestamp@32 area@36 geometry@44, where
    # area is i16 x, i16 y, u16 w, u16 h of one damaged rectangle.
    return {"fd": x11.XConnectionNumber(d), "dpy": d, "lib": damage,
            "handle": handle, "base": event_base.value,
            "event": (c.c_long * 24)(), "ring": ring, "file": f, "seq": 0}


def damage_step(state):
    # The record goes to its slot before head is updated, so the LCD reader
    # that follows head can never see a half-written rectangle.
    dpy = state["dpy"]
    reported = False
    pending = x11.XPending(dpy)
    while pending:
        pending -= 1
        x11.XNextEvent(dpy, c.byref(state["event"]))
        if c.cast(state["event"], c.POINTER(c.c_int))[0] != state["base"]:
            continue
        try:
            rect = struct.unpack_from("<hhHH", state["event"], 36)
        except Exception:
            continue
        reported = True
        seq = (state["seq"] + 1) & 0xffffffff
        state["seq"] = seq
        box = tuple(max(0, min(65535, v)) for v in rect)
        struct.pack_into("<IHHHHHH", state["ring"],
                         4 + 16 * ((seq - 1) % RING), seq, *box, 0, 0)
        struct.pack_into("<I", state["ring"], 0, seq)
    if reported:
        # Everything reported so far is in the ring: start the damage history
        # afresh. XFlush, not XSync - the injector must not wait on the server.
        state["lib"].XDamageSubtract(dpy, state["handle"], 0, 0)
        x11.XFlush(dpy)


if "--damage" in sys.argv:
    state = damage_setup()
    if state:
        while True:
            select.select([state["fd"]], [], [], 0.25)
            damage_step(state)
    sys.exit(0)

from focus import WindowLauncher
launcher = WindowLauncher(x11, display)


def dispatch(line):
    fields = line.split()
    if not 3 <= len(fields) <= 4:
        return
    op, x, y = fields[0].decode(), fields[1], fields[2]
    try:
        os.utime(LAST_INPUT)
    except OSError:
        pass
    if op == "open":
        launcher.open(x.decode())
        return
    if op == "ready":
        if os.environ.get("XDG_CURRENT_DESKTOP") == "XFCE":
            import time
            x11.XInternAtom.restype = c.c_ulong
            atom = c.c_ulong(x11.XInternAtom(display, b"_XSETTINGS_S0", 0))
            deadline = time.monotonic() + 90
            while not x11.XGetSelectionOwner(display, atom):
                if time.monotonic() >= deadline:
                    sys.exit("XFCE settings service did not claim its X selection")
                time.sleep(.2)
        x11.XSync(display, 0)
        (Path(os.environ["XDG_RUNTIME_DIR"]) / "input-ready").touch()
        return
    if op in ("click", "move", "tab"):
        xtst.XTestFakeMotionEvent(display, -1, int(x), int(y), 0)
    if op == "click":
        # Give the window manager time to route enter/press and acquire its
        # pointer grab: 5 ms press, 15 ms release. A fourth field restores
        # the old long release for a click landing on a still-cold launch
        # path ("click x y 65") if smoke ever shows lost clicks.
        release = int(fields[3]) if len(fields) > 3 else 15
        xtst.XTestFakeButtonEvent(display, 1, 1, 5)
        xtst.XTestFakeButtonEvent(display, 1, 0, release)
    elif op == "tab":
        code = x11.XKeysymToKeycode(display, 0xff09)
        xtst.XTestFakeKeyEvent(display, code, 1, 0)
        xtst.XTestFakeKeyEvent(display, code, 0, 0)
    elif op == "key":
        xtst.XTestFakeKeyEvent(display, int(x), int(y), 0)
    elif op == "button":
        xtst.XTestFakeButtonEvent(display, int(x), int(y), 0)
    elif op == "scroll":
        for _ in range(abs(int(y))):
            xtst.XTestFakeButtonEvent(display, int(x), 1, 0)
            xtst.XTestFakeButtonEvent(display, int(x), 0, 0)
    x11.XFlush(display)


state = damage_setup()
# prewarm.py reads this to stay out of the way while the pointer is in use.
LAST_INPUT = Path(os.environ["XDG_RUNTIME_DIR"]) / "last-input"
try:
    LAST_INPUT.touch()
except OSError:
    pass
fds = [0, x11.XConnectionNumber(display)]
buffer = b""
while True:
    for source in select.select(fds, [], [], 0.25)[0]:
        if source == 0:
            chunk = os.read(0, 256)
            if not chunk:
                # FIFO writer closed: same as the old stdin loop ending.
                sys.exit(0)
            buffer += chunk
            *lines, buffer = buffer.split(b"\n")
            for line in lines:
                if line:
                    dispatch(line)
        else:
            # Damage events ride the same connection; anything else here
            # (XTest replies) needs no handling.
            pass
    if state:
        damage_step(state)
    launcher.reap()
