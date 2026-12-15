"""Measure UI responsiveness from inside the X session; prints one Z50-UI-BENCH line.

Runs as uid 1000 with DISPLAY and XDG_RUNTIME_DIR set, hooked into session.sh
the same way the existing smoke scripts are. Screenshots are uploaded to the
fixture server on 10.0.2.2 (user-mode networking loopback to the host).
"""
import ctypes
import json
import os
import struct
import subprocess
import time
import urllib.request
from pathlib import Path

SERVER = 'http://10.0.2.2:BENCHPORT'
BUDGET = 850  # seconds from guest start before heavy optional steps are skipped

runtime = Path(os.environ['XDG_RUNTIME_DIR'])
results = {}
START = time.monotonic()

import gi
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, GdkPixbuf


def elapsed():
    return time.monotonic() - START


def uptime():
    return float(Path('/proc/uptime').read_text().split()[0])


T0_WALL = time.time()
T0_UP = uptime()


def up_at(mtime):
    # Convert a file's mtime into guest uptime using one clock anchor.
    return round(T0_UP + (mtime - T0_WALL), 3)


def say(msg):
    print('BENCH %5.1fs %s' % (elapsed(), msg), flush=True)


def fifo(line):
    with (runtime / 'pointer').open('w') as stream:
        stream.write(line)


def xdotool(*args):
    return subprocess.run(['xdotool'] + list(args), capture_output=True, text=True)


def windows(title):
    return xdotool('search', '--onlyvisible', '--name', title).stdout.split()


def damage_gen():
    try:
        with (runtime / 'damage').open('rb') as stream:
            return int.from_bytes(stream.read(4), 'little')  # u32 head at 0
    except OSError:
        return None


_x11 = ctypes.CDLL('libX11.so.6')
_x11.XOpenDisplay.restype = ctypes.c_void_p
_x11.XInternAtom.restype = ctypes.c_ulong
_xdpy = ctypes.c_void_p(_x11.XOpenDisplay(None))


def cardinals(wid, name, limit=8):
    # CARDINAL property of a window as a list ([] if absent or the window is gone).
    if not wid:
        return []
    actual, fmt, count, remaining = ctypes.c_ulong(), ctypes.c_int(), ctypes.c_ulong(), ctypes.c_ulong()
    data = ctypes.c_void_p()
    atom = _x11.XInternAtom(_xdpy, name, 0)
    rc = _x11.XGetWindowProperty(_xdpy, int(wid), atom, ctypes.c_long(0), ctypes.c_long(limit), 0,
                                 ctypes.c_ulong(0), ctypes.byref(actual), ctypes.byref(fmt), ctypes.byref(count),
                                 ctypes.byref(remaining), ctypes.byref(data))
    try:
        if rc or not data.value or fmt.value != 32 or not count.value:
            return []
        return [ctypes.cast(data, ctypes.POINTER(ctypes.c_ulong))[i] for i in range(min(count.value, limit))]
    finally:
        if data.value:
            _x11.XFree(data)


def frame_extents(wid):
    # JWM publishes its frame insets (left, right, top, bottom) as cardinals;
    # the title bar is inside the top inset.
    return cardinals(wid, b'_NET_FRAME_EXTENTS', 4) or None


def true_bounds(wid):
    # Client window position in root coordinates, straight from the server.
    # xdotool getwindowgeometry adds the frame extents on a reparented window
    # (seen: xdotool 46,122 against the real 44,82 with extents 2,2,40,2), so
    # its numbers put a "title bar" press inside the client.
    rr, x, y, w, h, bw, depth = (ctypes.c_ulong(), ctypes.c_int(), ctypes.c_int(), ctypes.c_uint(),
                                 ctypes.c_uint(), ctypes.c_uint(), ctypes.c_uint())
    dx, dy, child = ctypes.c_int(), ctypes.c_int(), ctypes.c_ulong()
    _x11.XGetGeometry(_xdpy, int(wid), ctypes.byref(rr), ctypes.byref(x), ctypes.byref(y),
                      ctypes.byref(w), ctypes.byref(h), ctypes.byref(bw), ctypes.byref(depth))
    _x11.XDefaultRootWindow.restype = ctypes.c_ulong
    _x11.XTranslateCoordinates(_xdpy, int(wid), _x11.XDefaultRootWindow(_xdpy), 0, 0,
                               ctypes.byref(dx), ctypes.byref(dy), ctypes.byref(child))
    _x11.XFlush(_xdpy)
    return [dx.value, dy.value, w.value, h.value]


def title_point(wid):
    # The press lands on the title text, away from JWM's title buttons: the
    # centre of a narrow title bar is already the minimize button.
    b = true_bounds(wid)
    return b[0] + b[2] // 2, b[1] - 20, b


def ring_rects(since_seq):
    # Damage ring: u32 head at 0, then 255 records (u32 seq, i16 x, i16 y,
    # u16 w, u16 h). Returns records newer than since_seq.
    try:
        data = (runtime / 'damage').read_bytes()
    except OSError:
        return []
    rects = []
    for k in range(max((len(data) - 4) // 16, 0)):
        seq, x, y, w, h = struct.unpack_from('<IhhHH', data, 4 + 16 * k)
        if seq and since_seq is not None and seq > since_seq:
            rects.append((x, y, w, h))
    return rects


def zombies_under_init():
    # Orphaned zombies reparented to PID 1; the r103 reaper must keep this
    # at zero once its 10 s scans have run twice.
    count = 0
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or entry.name == '1':
            continue
        try:
            stat = (entry / 'stat').read_text()
            fields = stat[stat.rindex(')') + 2:].split()
            if fields[0] == 'Z' and fields[1] == '1':
                count += 1
        except (OSError, ValueError, IndexError):
            continue
    return count


def upload(name, path):
    data = Path(path).read_bytes()
    for attempt in range(3):
        try:
            req = urllib.request.Request(SERVER + '/upload?name=' + name, data=data, method='POST')
            urllib.request.urlopen(req, timeout=15)
            return True
        except OSError:
            time.sleep(1)
    say('upload failed: ' + name)
    return False


def shot(name):
    root = Gdk.get_default_root_window()
    pix = Gdk.pixbuf_get_from_window(root, 0, 0, 720, 480)
    if pix is None:
        say('shot failed: ' + name)
        return False
    tmp = Path('/tmp') / ('bench-' + name + '.png')
    pix.savev(str(tmp), 'png', [], [])
    return upload(name + '.png', tmp)


def wait_for(check, label, deadline_s):
    end = time.monotonic() + deadline_s
    while time.monotonic() < end:
        if check():
            say(label)
            return True
        time.sleep(0.1)
    say('TIMEOUT ' + label)
    return False


def close_window(wid, processes=()):
    xdotool('windowclose', wid)
    for _ in range(50):
        if not xdotool('search', '--onlyvisible', '--name', '^%s$' % wid).stdout and wid not in windows_by_id():
            break
        time.sleep(0.2)
    for pattern in processes:
        subprocess.run(['pkill', '-f', pattern], capture_output=True)
    time.sleep(1.0)


def windows_by_id():
    # All client window ids, used to confirm a close took effect.
    return xdotool('search', '--onlyvisible', '--name', '').stdout.split()


# ---- boot: stage markers from file creation times -------------------------
ready = {}
wait_for(lambda: (runtime / 'wm-ready').exists() and (runtime / 'input-ready').exists()
         and (runtime / 'damage').is_file() and (runtime / 'damage').stat().st_size >= 4,
         'desktop ready', 240)

def mtime_of(name):
    path = runtime / name
    try:
        return up_at(path.stat().st_mtime)
    except OSError:
        return None

results['boot'] = {
    'bench_start_s': round(T0_UP, 3),
    'xvfb_display_s': mtime_of('x-display'),
    'wm_ready_s': mtime_of('wm-ready'),
    'input_ready_s': mtime_of('input-ready'),
    'damage_ready_s': mtime_of('damage'),
    'method': 'guest uptime at script start plus runtime file mtimes; x11-ready itself is reported by the host from the serial log',
}
shot('1-desktop-ready')

# Orphan-reaping probe: a shell exits without waiting for its background
# sleep, so init (PID 1) adopts it; SIGKILL then leaves a zombie that only
# a reaping init removes. The r102 init keeps the zombie; the r103 reaper
# collects it within two 10 s scans.
subprocess.Popen(['sh', '-c', 'sleep 600 & echo $! > /tmp/bench-orphan.pid'])
orphan_pid = None
for _ in range(20):
    if Path('/tmp/bench-orphan.pid').is_file():
        try:
            orphan_pid = int(Path('/tmp/bench-orphan.pid').read_text().strip())
            break
        except (OSError, ValueError):
            pass
    time.sleep(0.2)
if orphan_pid:
    try:
        os.kill(orphan_pid, 9)
        results['orphan_probe'] = {'pid': orphan_pid, 'killed': True}
        say('orphan probe: killed %d (zombie under init until reaped)' % orphan_pid)
    except OSError:
        pass

# ---- settings: resident tap path first, then a true cold start ------------
def proc_running(fragment):
    # /proc/<pid>/comm is truncated to 15 characters; zombies do not count.
    for entry in Path('/proc').iterdir():
        if entry.name.isdigit():
            try:
                if fragment not in (entry / 'comm').read_text():
                    continue
                state = (entry / 'stat').read_text().rsplit(')', 1)[1].split()[0]
                if state != 'Z':
                    return True
            except (OSError, ValueError):
                continue
    return False


def kill_matching(fragment):
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            if fragment in (entry / 'comm').read_text():
                os.kill(int(entry.name), 15)
        except (OSError, ValueError):
            continue


# The resident prelaunch starts after input-ready; give it up to 45 s to
# appear before falling back to the cold path (r102 has no resident at all).
end = time.monotonic() + 45
while time.monotonic() < end and not proc_running('xfce4-settings-'):
    time.sleep(0.5)
results['settings_resident'] = proc_running('xfce4-settings-')
if results['settings_resident']:
    # Wait out the prelaunch: the window must be mapped once and really
    # minimized (WM_STATE iconic), and the helper's half-second re-check must
    # be over. Before the first map the window already carries its name, so
    # "named but not visible" would tap an app that is still starting and
    # time its startup instead of the raise.
    def resident_state():
        try:
            found = xdotool('search', '--name', '^Settings$').stdout.split()
            return cardinals(int(found[-1]) if found else 0, b'WM_STATE', 2)[:1]
        except (ValueError, OSError):
            return []

    wait_for(lambda: resident_state() == [3], 'resident settings minimized', 120)
    time.sleep(1.2)
    gen0 = damage_gen()
    t = time.monotonic()
    fifo('open settings 0\n')
    tap = wait_for(lambda: windows('^Settings$') and xdotool('getactivewindow').stdout.strip() in windows('^Settings$')
                   and damage_gen() != gen0, 'resident settings raised by tap', 120)
    results['settings_tap_s'] = round(time.monotonic() - t, 3) if tap else None
    say('settings tap: %s' % results['settings_tap_s'])
    if not tap:
        say('tap diag: wins=%r active=%r dmg=%s gen0=%s' % (
            windows('^Settings$'), xdotool('getactivewindow').stdout.strip(),
            damage_gen(), gen0))
    if windows('^Settings$'):
        xdotool('windowclose', windows('^Settings$')[0])
    # A dying GTK instance can swallow the next single-instance launch
    # (D-Bus activation forwards to the old process), so wait out the full
    # death - SIGTERM, then SIGKILL - before the cold run.
    for signal in (15, 9):
        if not proc_running('xfce4-settings-'):
            break
        kill_matching('xfce4-settings-')
        wait_for(lambda: not proc_running('xfce4-settings-'), 'resident gone (signal %d)' % signal, 25)
    wait_for(lambda: not windows('^Settings$') and not proc_running('xfce4-settings-'),
             'resident settings closed', 30)

# true cold start, the same path the tray uses
gen0 = damage_gen()
t = time.monotonic()
subprocess.Popen(['sh', '/opt/z50/launch.sh', 'settings'],
                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
found = wait_for(lambda: windows('^Settings$'), 'settings window mapped', 300)
results['settings_cold_s'] = round(time.monotonic() - t, 3) if found else None
results['settings_cold_found'] = bool(found)
results['settings_cold_damage_generations'] = None if damage_gen() is None or gen0 is None else damage_gen() - gen0
if not found:
    say('aborting: no Settings window')
    print('Z50-UI-BENCH ' + json.dumps(results), flush=True)
    raise SystemExit(0)
wid = windows('^Settings$')[0]
shot('2-settings-open')

# ---- drag the title bar: press, 15 paced moves, release --------------------
# xdotool getwindowgeometry on a reparented window reports the client position
# plus the frame extents, so every point here comes from the real window
# position. The Settings window starts wedged between the top edge and the
# tray: JWM snaps the first few downward moves back (snap distance 5), x is
# the free axis and the indicator of "the window follows the pointer".
sx, sy, b0 = title_point(wid)
extents = frame_extents(wid)
gen0 = damage_gen()
fifo('move %d %d\n' % (sx, sy))
time.sleep(0.4)
t0 = time.monotonic()
fifo('button 1 1\n')
time.sleep(0.3)
positions, latencies = [], []
last = tuple(b0[:2])
for i in range(1, 16):
    fifo('move %d %d\n' % (sx - 2 * i, sy + i))
    sent = time.monotonic()
    end = sent + 0.1
    while time.monotonic() < end:
        b = true_bounds(wid)
        if tuple(b[:2]) != last:
            latencies.append(round((time.monotonic() - sent) * 1000, 1))
            last = tuple(b[:2])
        positions.append(b[:2])
        time.sleep(0.02)
    if i == 8:
        shot('3-during-drag')
held = true_bounds(wid)[:2]
recs_held = ring_rects(gen0 or 0)
fifo('button 1 0\n')
time.sleep(0.4)
after = true_bounds(wid)
lat_sorted = sorted(latencies)
results['drag'] = {
    'moves': 15,
    'press_point': [sx, sy],
    'frame_extents': extents,
    'start': b0[:2],
    'while_held': held,
    'after_release': after[:2],
    'window_followed': held != b0[:2],
    'positions_seen_while_held': len(set(map(tuple, positions))),
    'move_to_move_ms_median': lat_sorted[len(lat_sorted) // 2] if lat_sorted else None,
    'move_to_move_ms_max': lat_sorted[-1] if lat_sorted else None,
    'duration_s': round(time.monotonic() - t0, 3),
    'damage_generations': None if None in (gen0, damage_gen()) else damage_gen() - gen0,
    'damage_rects_while_held': len(recs_held),
    'damage_rect_sizes': sorted(set((w, h) for _, _, w, h in recs_held))[:8],
}
say('drag done: %s' % json.dumps(results['drag']))
shot('4-after-drag')

# ---- tap on a button: first repaint and the moment the action completes ---
# A GTK toggle button of our own: the toggled state always repaints on
# release, so "done" is when the tap has finished its work (r102 held the
# button 65 ms, r103 releases after 15 ms).
pad_code = ("import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk;"
            "w = Gtk.Window(title='TogglePad'); w.set_default_size(300, 140); w.set_resizable(False);"
            "w.add(Gtk.ToggleButton(label='Toggle')); w.show_all(); Gtk.main()")
pad = subprocess.Popen(['python3', '-c', pad_code], env=dict(os.environ, GTK_CSD='0'),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
pad_found = wait_for(lambda: windows('^TogglePad$'), 'toggle pad mapped', 60)
clicks = []
if pad_found:
    pad_found = windows('^TogglePad$')
    time.sleep(1.5)
    pb = true_bounds(int(pad_found[0]))
    fifo('click %d %d\n' % (pb[0] + pb[2] // 2, pb[1] + pb[3] // 2))  # the first click only focuses
    time.sleep(1.5)
    for i in range(10):
        seen = damage_gen()
        t = time.monotonic()
        fifo('click %d %d\n' % (pb[0] + pb[2] // 2, pb[1] + pb[3] // 2))
        first = last = None
        # "done" is the last repaint before 300 ms of quiet (1.5 s at most).
        while time.monotonic() - (last or t) < 0.3 and time.monotonic() - t < 1.5:
            gen = damage_gen()
            if gen != seen:
                seen = gen
                now = time.monotonic()
                first = first if first is not None else now
                last = now
            time.sleep(0.004)
        clicks.append(None if first is None else
                      {'first_ms': round((first - t) * 1000, 1), 'done_ms': round((last - t) * 1000, 1)})
        time.sleep(0.3)
    xdotool('windowclose', pad_found[0])
pad.terminate()
done = sorted(c['done_ms'] for c in clicks if c)
firsts = sorted(c['first_ms'] for c in clicks if c)
results['click_to_damage_ms'] = {
    'target': 'GTK toggle button: first repaint / action completed',
    'samples': clicks,
    'hits': len(done),
    'median_first_ms': firsts[len(firsts) // 2] if firsts else None,
    'median_done_ms': done[len(done) // 2] if done else None,
}
say('click_to_damage: %s' % json.dumps(results['click_to_damage_ms']))

# ---- warm second launch: raise the open window through the FIFO -----------
xdotool('windowminimize', '--sync', wid)
time.sleep(0.5)
gen0 = damage_gen()
t = time.monotonic()
fifo('open settings 0\n')
raised = wait_for(lambda: windows('^Settings$') and xdotool('getactivewindow').stdout.strip() in windows('^Settings$')
                  and damage_gen() != gen0, 'settings raised again', 120)
results['settings_focus_s'] = round(time.monotonic() - t, 3) if raised else None
results['settings_focus_raised'] = bool(raised)
close_window(wid)
results['settings_closed'] = not windows('^Settings$')
say('settings closed: %s' % results['settings_closed'])


# ---- browser cold start ---------------------------------------------------
if elapsed() < BUDGET - 200:
    gen0 = damage_gen()
    t = time.monotonic()
    subprocess.Popen(['sh', '/opt/z50/launch.sh', 'web'],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    bfound = wait_for(lambda: windows('^Browser$'), 'browser window mapped', 420)
    results['browser_cold_s'] = round(time.monotonic() - t, 3) if bfound else None
    results['browser_cold_found'] = bool(bfound)
    results['browser_cold_damage_generations'] = None if None in (gen0, damage_gen()) else damage_gen() - gen0
    if bfound:
        bid = windows('^Browser$')[0]
        close_window(bid, processes=('browser.py',))
        results['browser_closed'] = not windows('^Browser$')
    say('browser done')
else:
    results['browser_cold_s'] = None
    results['browser_skipped'] = 'guest budget exhausted'

# ---- idle CPU over 20 s ---------------------------------------------------
def snap_cpu():
    out = {}
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            stat = (entry / 'stat').read_text()
            comm = (entry / 'comm').read_text().strip()
            fields = stat[stat.rindex(')') + 2:].split()
            out[int(entry.name)] = (comm, int(fields[11]) + int(fields[12]))
        except (OSError, ValueError, IndexError):
            continue
    return out

time.sleep(2.0)
first = snap_cpu()
t = time.monotonic()
time.sleep(20.0)
second = snap_cpu()
dt = time.monotonic() - t
per_cpu = []
for pid, (comm, ticks) in second.items():
    delta = ticks - first.get(pid, (comm, 0))[1]
    if delta > 0 or pid in first:
        per_cpu.append((round(delta * 100.0 / 100.0 / dt, 2), pid, comm))
per_cpu.sort(reverse=True)
results['idle_cpu'] = {
    'sample_s': round(dt, 2),
    'hz': 100,
    'top': [{'percent': p, 'pid': pid, 'comm': comm} for p, pid, comm in per_cpu[:12]],
    'total_percent': round(sum(p for p, _, _ in per_cpu), 2),
}
say('idle_cpu total %s' % results['idle_cpu']['total_percent'])

results['mem_available_kb'] = next((int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines()
                                    if line.startswith('MemAvailable:')), None)

# ---- player: only when the media layer is present -------------------------
def vlc_measure(path):
    import ctypes as c
    class MediaStats(c.Structure):
        _fields_ = [(name, c.c_float if 'bitrate' in name else c.c_int) for name in
                    ('read_bytes', 'input_bitrate', 'demux_bytes', 'demux_bitrate',
                     'corrupted', 'discontinuities', 'decoded_video', 'decoded_audio',
                     'displayed', 'lost', 'played_audio', 'lost_audio', 'sent_packets',
                     'sent_bytes', 'send_bitrate')]
    lib = c.CDLL('libvlc.so.5')
    ptr = c.c_void_p

    def bind(name, result, *args):
        fn = getattr(lib, 'libvlc_' + name)
        fn.restype, fn.argtypes = result, args
        return fn
    new = bind('new', ptr, c.c_int, c.POINTER(c.c_char_p))
    media_new = bind('media_new_path', ptr, ptr, c.c_char_p)
    player_new = bind('media_player_new_from_media', ptr, ptr)
    play = bind('media_player_play', c.c_int, ptr)
    state = bind('media_player_get_state', c.c_int, ptr)
    stats = bind('media_get_stats', c.c_int, ptr, c.POINTER(MediaStats))
    args = (b'--no-audio', b'--no-video-title-show', b'--avcodec-hw=none', b'--vout=xcb_x11', b'--stats')
    start, cpu = time.monotonic(), time.process_time()
    vlc = new(len(args), (c.c_char_p * len(args))(*args))
    if not vlc:
        raise RuntimeError('VLC initialization failed')
    media = player = None
    probe = {}
    try:
        media = media_new(vlc, str(path).encode())
        player = player_new(media) if media else None
        if not player or play(player) != 0:
            raise RuntimeError('VLC could not start the clip')
        peak = {'decoded_video': 0, 'displayed': 0, 'lost': 0}
        first = None
        end = time.monotonic() + 90
        while time.monotonic() < end:
            sample = MediaStats()
            if stats(media, c.byref(sample)):
                for field in peak:
                    peak[field] = max(peak[field], getattr(sample, field))
                if first is None and peak['displayed']:
                    first = round(time.monotonic() - start, 3)
            # Once frames flow: one click->damage sample and a 1 s damage
            # rate, to see whether playback keeps the input path live.
            # Video keeps the ring hot anyway, so the click sample bounds
            # the input latency instead of isolating the click.
            if first is not None and not probe and damage_gen() is not None:
                gen = damage_gen()
                clicked = time.monotonic()
                fifo('click 360 240\n')
                hit = None
                while time.monotonic() - clicked < 1.5:
                    if damage_gen() != gen:
                        hit = round((time.monotonic() - clicked) * 1000, 1)
                        break
                    time.sleep(0.005)
                probe['click_to_damage_ms'] = hit
                gens = damage_gen()
                time.sleep(1.0)
                now = damage_gen()
                if None not in (gens, now):
                    probe['damage_per_s_playback'] = round(now - gens, 1)
            status = state(player)
            if first is not None and (status == 6 or time.monotonic() - start > first + 6):
                return {'first_frame_s': first, **peak, **probe,
                        'wall_s': round(time.monotonic() - start, 3),
                        'process_cpu_s': round(time.process_time() - cpu, 3)}
            if status in (5, 7):
                raise RuntimeError('VLC ended in state %s' % status)
            time.sleep(0.10)
        raise RuntimeError('VLC timed out')
    finally:
        if player:
            bind('media_player_stop', None, ptr)(player)
            bind('media_player_release', None, ptr)(player)
        if media:
            bind('media_release', None, ptr)(media)
        bind('release', None, ptr)(vlc)


if elapsed() < BUDGET - 80:
    player = {'skipped': None}
    clip = None
    for candidate in (Path('/media/Card/DCIM/TEST.MP4'), Path('/tmp/bench-clip.mp4')):
        if candidate.is_file() and candidate.stat().st_size > 512:
            clip = candidate
            break
    if clip is None:
        try:
            urllib.request.urlretrieve(SERVER + '/sample.mp4', '/tmp/bench-clip.mp4')
            clip = Path('/tmp/bench-clip.mp4')
        except OSError:
            pass
    if clip is None:
        player = {'skipped': 'no test clip (needs --video or a card fixture)'}
    else:
        try:
            player = vlc_measure(clip)
            timing = subprocess.run(['python3', '/opt/z50/video_timing.py', str(clip)],
                                    capture_output=True, text=True, timeout=300)
            for line in timing.stdout.splitlines():
                if line.startswith('Z50-DECODE-TIMING '):
                    player['gst_decode'] = json.loads(line.split(' ', 1)[1])
        except Exception as error:  # the player probe must not lose the run
            player = {'error': str(error)}
    results['player'] = player
    say('player: %s' % json.dumps(player)[:200])
else:
    results['player'] = {'skipped': 'guest budget exhausted'}

results['zombies'] = zombies_under_init()
say('zombies under init: %d' % results['zombies'])
say('done')
print('Z50-UI-BENCH ' + json.dumps(results), flush=True)
