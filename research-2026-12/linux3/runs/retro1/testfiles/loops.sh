echo RUN-NES
/test/mednafen -force_module nes -video.driver softfb -video.fs 0 -video.frameskip 1 -sound 0 -nes.videoip 0 -nes.xscale 1.5 -nes.yscale 1.5 -nes.input.port1 gamepad -nes.input.port1.gamepad.up 'keyboard 0x0 82' -nes.input.port1.gamepad.down 'keyboard 0x0 81' -nes.input.port1.gamepad.left 'keyboard 0x0 80' -nes.input.port1.gamepad.right 'keyboard 0x0 79' -nes.input.port1.gamepad.start 'keyboard 0x0 40' -nes.input.port1.gamepad.a 'keyboard 0x0 27' -nes.input.port1.gamepad.b 'keyboard 0x0 29' -nes.input.port1.gamepad.select 'keyboard 0x0 43' /test/dummy.nes > /tmp/engine 2>&1 &
pid=$!
w=""
for n in $(seq 1 80); do
  kill -0 "$pid" || break
  w=$(xdotool search --onlyvisible --pid $pid 2>/dev/null | head -1)
  [ -n "$w" ] && break
  sleep .25
done
if [ -n "$w" ]; then
    echo WINDOW
    xdotool getwindowgeometry "$w"
    xdotool windowfocus "$w" key Right key x key Return
    sleep 1
    xdotool key Escape
fi
for n in $(seq 1 10); do kill -0 "$pid" 2>/dev/null || break; sleep .25; done
kill "$pid" 2>/dev/null || true
wait "$pid"
echo ENGINE-EXIT-$?
tail -17 /tmp/engine
echo RUN-SEGA
/test/mednafen -force_module md -video.driver softfb -video.fs 0 -video.frameskip 1 -sound 0 -md.videoip 0 -md.xscale 1.5 -md.yscale 1.5 -md.input.port1 gamepad6 -md.input.port1.gamepad6.up 'keyboard 0x0 82' -md.input.port1.gamepad6.down 'keyboard 0x0 81' -md.input.port1.gamepad6.left 'keyboard 0x0 80' -md.input.port1.gamepad6.right 'keyboard 0x0 79' -md.input.port1.gamepad6.start 'keyboard 0x0 40' -md.input.port1.gamepad6.a 'keyboard 0x0 4' -md.input.port1.gamepad6.b 'keyboard 0x0 29' -md.input.port1.gamepad6.c 'keyboard 0x0 27' -md.input.port1.gamepad6.x 'keyboard 0x0 20' -md.input.port1.gamepad6.y 'keyboard 0x0 22' -md.input.port1.gamepad6.z 'keyboard 0x0 26' -md.input.port1.gamepad6.mode 'keyboard 0x0 43' /test/dummy.md > /tmp/engine 2>&1 &
pid=$!
w=""
for n in $(seq 1 80); do
  kill -0 "$pid" || break
  w=$(xdotool search --onlyvisible --pid $pid 2>/dev/null | head -1)
  [ -n "$w" ] && break
  sleep .25
done
if [ -n "$w" ]; then
    echo WINDOW
    xdotool getwindowgeometry "$w"
    xdotool windowfocus "$w" key Right key x key Return
    sleep 1
    xdotool key Escape
fi
for n in $(seq 1 10); do kill -0 "$pid" 2>/dev/null || break; sleep .25; done
kill "$pid" 2>/dev/null || true
wait "$pid"
echo ENGINE-EXIT-$?
tail -17 /tmp/engine
echo RUN-SNES
/test/mednafen -force_module snes_faust -video.driver softfb -video.fs 0 -video.frameskip 1 -sound 0 -snes_faust.videoip 0 -snes_faust.xscale 1.5 -snes_faust.yscale 1.5 -snes_faust.input.port1 gamepad -snes_faust.input.port1.gamepad.up 'keyboard 0x0 82' -snes_faust.input.port1.gamepad.down 'keyboard 0x0 81' -snes_faust.input.port1.gamepad.left 'keyboard 0x0 80' -snes_faust.input.port1.gamepad.right 'keyboard 0x0 79' -snes_faust.input.port1.gamepad.start 'keyboard 0x0 40' -snes_faust.input.port1.gamepad.a 'keyboard 0x0 27' -snes_faust.input.port1.gamepad.b 'keyboard 0x0 29' -snes_faust.input.port1.gamepad.select 'keyboard 0x0 43' -snes_faust.input.port1.gamepad.x 'keyboard 0x0 22' -snes_faust.input.port1.gamepad.y 'keyboard 0x0 4' -snes_faust.input.port1.gamepad.l 'keyboard 0x0 20' -snes_faust.input.port1.gamepad.r 'keyboard 0x0 26' /test/dummy.sfc > /tmp/engine 2>&1 &
pid=$!
w=""
for n in $(seq 1 80); do
  kill -0 "$pid" || break
  w=$(xdotool search --onlyvisible --pid $pid 2>/dev/null | head -1)
  [ -n "$w" ] && break
  sleep .25
done
if [ -n "$w" ]; then
    echo WINDOW
    xdotool getwindowgeometry "$w"
    xdotool windowfocus "$w" key Right key x key Return
    sleep 1
    xdotool key Escape
fi
for n in $(seq 1 10); do kill -0 "$pid" 2>/dev/null || break; sleep .25; done
kill "$pid" 2>/dev/null || true
wait "$pid"
echo ENGINE-EXIT-$?
tail -17 /tmp/engine
