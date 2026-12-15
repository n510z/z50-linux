#!/bin/sh
set -eu
export HOME=/home/desktop USER=desktop LOGNAME=desktop DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000
# GTK client-side decorations hide the JWM frame: with a headerbar there is
# nothing for the WM to grab, so windows cannot be dragged or tiled. SSD
# keeps one titlebar style for every app.
export GDK_BACKEND=x11 NO_AT_BRIDGE=1 JSC_useJIT=false LIBGL_ALWAYS_SOFTWARE=1 GTK_CSD=0
export WEBKIT_DISABLE_COMPOSITING_MODE=1
export XDG_CACHE_HOME="$XDG_RUNTIME_DIR/cache"
cd "$HOME"
stamp() { read -r t rest < /proc/uptime; echo "stage=v4.$1 uptime=$t"; }
stamp session
ready="$XDG_RUNTIME_DIR/x-display"
Xvfb :0 -displayfd 3 -screen 0 720x480x24 -fbdir "$XDG_RUNTIME_DIR" -nocursor -extension GLX -nolisten tcp -s 0 -noreset 3>"$ready" &
xpid=$!
trap 'kill "$xpid" 2>/dev/null || true' EXIT
i=0
until [ -s "$ready" ]; do
    kill -0 "$xpid"
    i=$((i+1))
    [ "$i" -lt 800 ] || exit 1
    sleep .12
done
if [ -x /usr/bin/xfsettingsd ]; then export XDG_CURRENT_DESKTOP=XFCE; fi
stamp xvfb
jwm -f /opt/z50/jwmrc &
wm=$!
# Keep one FIFO descriptor across exec and fallback so no initial input is lost.
(
    exec 7<>"$XDG_RUNTIME_DIR/pointer"
    if ! /opt/z50/input <&7; then
        stamp input-fallback
        printf 'ready 0 0\n' >&7
        exec python3 -B /opt/z50/input.py <&7
    fi
) &
printf 'ready 0 0\n' > "$XDG_RUNTIME_DIR/pointer"
# Defer xfsettingsd/xfconfd until the desktop is already visible and interactive.
if [ -x /usr/bin/xfsettingsd ] || [ -s "$HOME/.config/z50-wifi.json" ]; then
    (
        while [ ! -e "$XDG_RUNTIME_DIR/input-ready" ] || [ ! -e "$XDG_RUNTIME_DIR/wm-ready" ]; do
            kill -0 "$wm" 2>/dev/null || exit 0
            sleep .25
        done
        stamp wm-input-ready
        if [ -s "$HOME/.config/z50-wifi.json" ]; then
            nice -n 6 python3 -B /opt/z50/wifi_profile.py --connect &
        fi
        sleep 4
        if [ -x /usr/bin/xfsettingsd ]; then exec xfsettingsd --disable-wm-check; fi
    ) &
fi
wait "$wm"
