#!/bin/sh
set -eu
export HOME=/home/desktop USER=desktop LOGNAME=desktop DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000
# GTK client-side decorations hide the JWM frame: with a headerbar there is
# nothing for the WM to grab, so windows cannot be dragged or tiled. SSD
# keeps one titlebar style for every app.
export GDK_BACKEND=x11 NO_AT_BRIDGE=1 JSC_useJIT=false LIBGL_ALWAYS_SOFTWARE=1 GTK_CSD=0
# Off switches for A/B timing runs: 0 skips the hot-set prewarm and the
# pre-launched Settings window (linux3: keep desktop light & responsive at idle).
prewarm=0
resident_settings=0
export XDG_CACHE_HOME="$XDG_RUNTIME_DIR/cache"
cd "$HOME"
ready="$XDG_RUNTIME_DIR/x-display"
Xvfb :0 -displayfd 3 -screen 0 720x480x24 -fbdir "$XDG_RUNTIME_DIR" -nocursor -nolisten tcp -s 0 -noreset 3>"$ready" &
xpid=$!
trap 'kill "$xpid" 2>/dev/null || true' EXIT
i=0
until [ -s "$ready" ]; do
    kill -0 "$xpid"
    i=$((i+1))
    [ "$i" -lt 800 ] || exit 1
    sleep .05
done
if [ -x /usr/bin/xfsettingsd ]; then export XDG_CURRENT_DESKTOP=XFCE; fi
jwm -f /opt/z50/jwmrc &
wm=$!
# One python process: pointer injection on stdin plus the damage ring.
python3 /opt/z50/input.py < "$XDG_RUNTIME_DIR/pointer" &
# The evdev setxkbmap call went away with xfconf; us is the X default.
printf 'ready 0 0\n' > "$XDG_RUNTIME_DIR/pointer"
# Defer xfsettingsd/xfconfd until the desktop is already visible and interactive.
if [ -x /usr/bin/xfsettingsd ]; then
    (
        while [ ! -e "$XDG_RUNTIME_DIR/input-ready" ] || [ ! -e "$XDG_RUNTIME_DIR/wm-ready" ]; do
            kill -0 "$wm" 2>/dev/null || exit 0
            sleep .25
        done
        sleep 2
        exec xfsettingsd --disable-wm-check
    ) &
fi
if [ "$prewarm" = 1 ]; then
    # Fill the page cache in idle gaps once taps are accepted: the helper
    # reads in small pieces and waits while the pointer or the screen is
    # busy. Missing files are skipped inside the helper.
    (
        nice -n 19 python3 -I /opt/z50/prewarm.py
        # Construct the GTK toolbar while idle. The first real open maps it
        # and starts WebKit. Standby must never raise an unsolicited window.
        if [ "$(awk '/^MemAvailable:/ { print $2 }' /proc/meminfo)" -ge 262144 ]; then
            exec sh /opt/z50/launch.sh --standby web
        fi
    ) &
fi
if [ "$resident_settings" = 1 ]; then
    # Pre-launch Settings once taps are accepted so a tray tap only raises
    # the window (~0.6 s instead of a ~18 s cold start). Minimize it so it
    # never covers the desktop before the user needs it. The old 1 s poll
    # left a tap that raised the window in the same second to be swallowed
    # by the minimize: poll at 0.25 s. Minimize as soon as the
    # window is on screen and never again after the half-second check, so
    # any later tap that re-raises the window wins.
    sh -c '
        i=0
        while [ ! -f "$XDG_RUNTIME_DIR/input-ready" ]; do
            i=$((i+1))
            [ "$i" -lt 4800 ] || exit 0
            sleep .25
        done
        sh /opt/z50/launch.sh --cold settings &
        # Settings will handle interactive requests for its entire lifetime.
        # Lower only this background window watcher after forking the app.
        renice 19 -p "$$" >/dev/null
        # --onlyvisible: the plain search also lists the window before its
        # first map, and a minimize sent before the manager has it is
        # dropped (seen in QEMU: Settings stayed on screen).
        w=
        i=0
        while [ -z "$w" ]; do
            i=$((i+1))
            [ "$i" -lt 960 ] || break
            w=$(xdotool search --onlyvisible --name "^Settings$" | tail -n 1)
            [ -n "$w" ] || sleep .25
        done
        if [ -n "$w" ]; then
            # A minimize sent before the manager has the window is dropped
            # (seen in QEMU: Settings stayed on screen), so check once more
            # half a second later. The second minimize only when no pointer
            # command arrived in between: a tap that re-raised the window
            # wins (input.py touches last-input on every command). On a busy
            # machine this helper runs seconds late, and a blind second
            # minimize swallowed a tap that came right after the first one.
            seen=$(stat -c %.9Y "$XDG_RUNTIME_DIR/last-input" 2>/dev/null || echo)
            xdotool windowminimize "$w"
            sleep .5
            if [ "$(stat -c %.9Y "$XDG_RUNTIME_DIR/last-input" 2>/dev/null || echo)" = "$seen" ] &&
                [ -n "$(xdotool search --onlyvisible --name "^Settings$" | tail -n 1)" ]; then
                xdotool windowminimize "$w"
            fi
        fi
    ' &
fi
wait "$wm"
