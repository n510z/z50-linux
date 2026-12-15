"""Warm the page cache for the first Settings and browser starts.

Use file-backed pages measured on the camera for Settings and the browser
toolbar. Fall back to path patterns when the installed files differ.

The warm-up stays out of the user's way: it reads in 1 MiB pieces and only
while nothing was touched and the screen was still for QUIET seconds, and it
keeps off the card for LAUNCH_HOLD seconds after a program starts (a program
that is starting reads the card itself). Reading a compressed layer costs
CPU that the tap being served needs more.
"""
import glob
import json
import os
import struct
import sys
import time

# Small shared files first: everything a Settings dialog, thunar or any GTK
# program needs (about 30 MiB). Then the browser's JavaScript engine and the
# WebKit library itself. The whole set is about 125 MiB; anything above the
# budget is left cold, in 1 MiB pieces, so a tap never waits behind it.
PATTERNS = (
    "/var/cache/fontconfig/*",
    "/usr/share/fonts/**/*.ttf",
    "/usr/share/icons/*/icon-theme.cache",
    "/usr/share/icons/Adwaita/48x48/**/*.png",
    "/usr/lib/*/gdk-pixbuf-2.0/2.10.0/loaders/*.so",
    "/usr/lib/*/gtk-3.0/3.0.0/immodules/*.so",
    "/usr/lib/*/gio/modules/*.so",
    # GTK and Xfce libraries shared by settings dialogs and thunar.
    "/usr/lib/*/libgdk*.so*",
    "/usr/lib/*/libgtk-3*.so*",
    "/usr/lib/*/libharfbuzz*.so*",
    "/usr/lib/*/libpango*.so*",
    "/usr/lib/*/libcairo*.so*",
    "/usr/lib/*/libxfce4*.so*",
    "/usr/lib/*/xfce4/**/*.so",
    "/usr/bin/xfce4-settings-manager",
    "/usr/bin/xfce4-display-settings",
    "/usr/bin/xfce4-keyboard-settings",
    "/usr/bin/xfce4-mouse-settings",
    "/usr/bin/xfsettingsd",
    "/usr/bin/thunar",
    # Python side of the browser wrapper (gi and the extension modules).
    "/usr/lib/*/girepository-1.0/*.typelib",
    "/usr/lib/python3/dist-packages/gi/*.so",
    "/usr/lib/python3/dist-packages/gi/overrides/*.py",
    "/usr/lib/python3*/*-dynload/*.so",
    "/usr/bin/python3*",
    # The browser.
    "/usr/lib/*/libjavascriptcoregtk-4*.so*",
    "/usr/lib/*/libwebkit2gtk-4*.so*",
    "/usr/lib/*/webkit2gtk-4.*/WebKit*",
)

BUDGET = 150 * 1024 * 1024  # cap: cache reclaims anyway, stop early
PAUSE = 8 * 1024 * 1024     # breathe a second between 8 MiB chunks
PIECE = 1024 * 1024         # one read-ahead window; the yield check runs between pieces
QUIET = 1.5                 # seconds without input or a busy screen before a piece
POLL = 0.5
BUSY_AREA = 13824           # damaged pixels between two polls that mean "busy": 4 % of 720x480
RING_RECORDS = 255          # the ring is u32 head + 255 records (u32 seq, i16 x, i16 y, u16 w, u16 h, pad)
MAX_HOLD = 600              # held this long in total: the user needs the machine, give the rest up
REPORT_EVERY = 32 * 1024 * 1024  # one journal line per so much warmed
RUNTIME = os.environ.get("XDG_RUNTIME_DIR", "/run/user/1000")
RING = os.path.join(RUNTIME, "damage")  # written by input.py on every screen change
LAST_INPUT = os.path.join(RUNTIME, "last-input")  # touched by input.py on every pointer command
LAST_LAUNCH = os.path.join(RUNTIME, "last-launch")  # touched by launch.sh when a program starts
LAUNCH_HOLD = 45            # a starting program reads the card itself: stay off it this long

_screen = [None, 0.0]  # ring head at the previous poll, and when the screen was last busy
_held = 0.0
_started = time.monotonic()


def _age(path):
    # Seconds since the file was last touched; huge when there is no file.
    try:
        return time.time() - os.stat(path).st_mtime
    except OSError:
        return 1 << 30


def screen_quiet_seconds():
    # Seconds since the screen last changed noticeably. Small periodic
    # repaints (the tray clock every second, a text cursor) do not count:
    # they would hold the warm-up forever on an idle desktop.
    global _screen
    try:
        with open(RING, "rb") as stream:
            data = stream.read()
    except OSError:
        return time.monotonic() - _screen[1]
    now = time.monotonic()
    if len(data) < 4:
        _screen[1] = now
        return 0
    head = int.from_bytes(data[:4], "little")
    previous = _screen[0]
    _screen[0] = head
    if head == previous:
        return now - _screen[1]
    count = RING_RECORDS + 1 if previous is None else (head - previous) & 0xffffffff
    if count > RING_RECORDS:
        area = BUSY_AREA  # first poll, or more changes than the ring holds
    else:
        area = 0
        for seq in range(previous + 1, head + 1):
            try:
                _, _, _, width, height = struct.unpack_from("<IhhHH", data, 4 + 16 * ((seq - 1) % RING_RECORDS))
            except struct.error:
                area = BUSY_AREA  # unreadable record: assume the worst
                break
            area += width * height
    if area >= BUSY_AREA:
        _screen[1] = now
    return now - _screen[1]


def wait_quiet():
    # Hold the warm-up while the machine is in use: after any pointer command
    # or a noticeable screen change for QUIET seconds, after a program start
    # for LAUNCH_HOLD seconds. False: held long enough, the rest is given up.
    global _held
    while _held < MAX_HOLD:
        if (_age(LAST_INPUT) >= QUIET and _age(LAST_LAUNCH) >= LAUNCH_HOLD
                and screen_quiet_seconds() >= QUIET):
            return True
        time.sleep(POLL)
        _held += POLL
    return False


def warm(path, limit, ranges=None):
    # WILLNEED pulls the pages in without a userspace copy, one piece at a
    # time so the yield check runs often, never more than limit bytes.
    # Missing files and unreadable paths are expected here; stay silent about
    # them. Returns the bytes warmed, or -1 when the machine stayed busy and
    # the rest is given up.
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return 0
    try:
        warmed = 0
        size = os.fstat(fd).st_size
        for start, span in ranges if ranges is not None else [(0, size)]:
            end = min(size, start + span, start + limit - warmed)
            for offset in range(start, end, PIECE):
                if not wait_quiet():
                    return -1
                length = min(PIECE, end - offset)
                try:
                    os.posix_fadvise(fd, offset, length, os.POSIX_FADV_WILLNEED)
                except AttributeError:
                    os.lseek(fd, offset, os.SEEK_SET)
                    os.read(fd, length)
                except OSError:
                    return warmed
                warmed += length
            if warmed >= limit:
                break
        return warmed
    finally:
        os.close(fd)


def report(warmed, outcome):
    # session.sh's stderr goes to the boot journal: a few short lines tell on
    # the camera how far the warm-up got, how long it took and how long it
    # waited for the user.
    print("prewarm: %d MiB at %d s (held %d s), %s"
          % (warmed >> 20, time.monotonic() - _started, _held, outcome), file=sys.stderr, flush=True)


def startup_ranges(profile="/opt/z50/startup-pages.json"):
    try:
        with open(profile, encoding="utf-8") as source:
            model = json.load(source)
        page = model["page"]
        if page != os.sysconf("SC_PAGE_SIZE"):
            return []
        files = []
        for name, size, mtime, runs in model["files"]:
            info = os.stat(name)
            if (info.st_size, int(info.st_mtime)) != (size, mtime):
                return []
            files.append((name, [(page * start, page * count) for start, count in runs]))
        return files
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return []


def main():
    warmed = paused = 0
    # One library often has two names (soname link); cached pages are shared
    # per file, so a second name must not use the budget.
    names, nodes = set(), set()
    profile = startup_ranges()
    if profile:
        groups = [profile]
        print("prewarm: using measured startup pages", file=sys.stderr, flush=True)
    else:
        groups = ([(p, None) for p in sorted(glob.glob(pattern, recursive=True))]
                  for pattern in PATTERNS)
    for group in groups:
        for path, ranges in group:
            try:
                info = os.stat(path)
            except OSError:
                continue
            name, node = os.path.realpath(path), (info.st_dev, info.st_ino)
            if name in names or node in nodes:
                continue
            names.add(name)
            nodes.add(node)
            size = warm(path, BUDGET - warmed, ranges)
            if size < 0:
                report(warmed, "gave up: the machine stayed busy")
                return
            if (warmed + size) // REPORT_EVERY > warmed // REPORT_EVERY:
                report(warmed + size, "so far")
            warmed += size
            paused += size
            if paused >= PAUSE:
                paused = 0
                time.sleep(1)
            if warmed >= BUDGET:
                report(warmed, "budget reached")
                return
    report(warmed, "done")


if __name__ == "__main__":
    main()
