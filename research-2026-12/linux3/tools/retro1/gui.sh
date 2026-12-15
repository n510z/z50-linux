#!/bin/sh
export DISPLAY=:0 HOME=/home/desktop USER=desktop XDG_RUNTIME_DIR=/run/user/1000 NO_AT_BRIDGE=1 LANG=C.UTF-8 GTK_CSD=0
export XDG_CACHE_HOME=$XDG_RUNTIME_DIR/cache
ls -l /dev/z50pad /media/Card/ROMS/NES/ /media/Card/RETRO
grep Retro /opt/z50/jwmrc
Xvfb :0 -screen 0 720x480x24 -nolisten tcp -extension GLX -displayfd 3 3>/tmp/ready &
for n in $(seq 1 80); do [ -s /tmp/ready ] && break; sleep .5; done
app() { /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups "$@"; }
app jwm -f /opt/z50/jwmrc &
app sh -c 'exec 7<>/run/user/1000/pointer; exec /opt/z50/input <&7' &
python3 -B /test/pad-test.py &
app /opt/z50/retro > /tmp/retrolog 2>&1 &
launcher=$!
for n in $(seq 1 120); do
    kill -0 "$launcher" || break
    w=$(xdotool search --onlyvisible --name '^Z50 Retro$' | head -1)
    [ -n "$w" ] && break
    sleep .5
done
cat /tmp/retrolog
command -v tar;command -v sha256sum;command -v dd
[ -n "$w" ] || { echo NO-LAUNCHER; exit 1; }
echo LAUNCHER-PASS
eval "$(xdotool getwindowgeometry --shell "$w")"
echo "geom $WIDTH $HEIGHT at $X $Y"
xdotool windowfocus $w
touch /tmp/go
for n in $(seq 1 60); do
    m=
    for path in /proc/[0-9]*/comm; do
        read -r name < "$path" || continue
        if [ "$name" = mednafen ]; then
            p=${path%/comm}
            m=$(xdotool search --onlyvisible --pid "${p##*/}" 2>/dev/null | head -1)
            [ -n "$m" ] && break
        fi
    done
    [ -n "$m" ] && break
    sleep .5
done
cat /tmp/retrolog
tail -12 /run/user/1000/retro.log
[ -n "$m" ] || { echo NO-ENGINE; exit 1; }
xdotool getwindowname "$m"
xdotool getwindowgeometry "$m"
echo GUI-ENGINE-PASS
xdotool windowfocus "$m"
sleep 1
touch /tmp/exitgame
sleep 5
if grep -q 'retro.return' /tmp/retrolog; then echo GUI-RETURN-PASS; fi
cat /tmp/retrolog
