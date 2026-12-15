#!/bin/sh
set -eu
umask 077
dir=/run/user/1000/cache/retro
archive=/media/Card/RETRO/PLAYER.TGZ
export MEDNAFEN_HOME="$HOME/.local/share/z50-retro"
mkdir -p "$dir" "$MEDNAFEN_HOME"
cd "$dir"
if [ ! -x mednafen ] || [ ! -f 3a61e6beaea6e95ac4dadb88a65bb9322ef603fa3c5637f50ba92ce2434dcc42.ok ]; then
    rm -f 3a61e6beaea6e95ac4dadb88a65bb9322ef603fa3c5637f50ba92ce2434dcc42.ok
    dd if="$archive" of=pack.gz bs=65536 count=128 2>/dev/null
    echo '3a61e6beaea6e95ac4dadb88a65bb9322ef603fa3c5637f50ba92ce2434dcc42  pack.gz' | sha256sum -c -
    tar -xzf pack.gz
    rm -f pack.gz
    touch 3a61e6beaea6e95ac4dadb88a65bb9322ef603fa3c5637f50ba92ce2434dcc42.ok
fi
export LD_LIBRARY_PATH="$dir/lib" SDL_VIDEODRIVER=x11 SDL_RENDER_DRIVER=software SDL_AUDIODRIVER=dummy
cd "$MEDNAFEN_HOME"
case "$1" in
NES) exec "$dir/mednafen" -force_module nes -video.driver softfb -video.fs 1 -nes.stretch aspect -video.blit_timesync 0 -video.frameskip 1 -sound 0 -nes.videoip 0 -nes.xscale 1.5 -nes.yscale 1.5 -nes.input.port1 gamepad -nes.input.port1.gamepad.up 'keyboard 0x0 82' -nes.input.port1.gamepad.down 'keyboard 0x0 81' -nes.input.port1.gamepad.left 'keyboard 0x0 80' -nes.input.port1.gamepad.right 'keyboard 0x0 79' -nes.input.port1.gamepad.start 'keyboard 0x0 40' -nes.input.port1.gamepad.a 'keyboard 0x0 27' -nes.input.port1.gamepad.b 'keyboard 0x0 29' -nes.input.port1.gamepad.select 'keyboard 0x0 43' "$2" ;;
SEGA) exec "$dir/mednafen" -force_module md -video.driver softfb -video.fs 1 -md.stretch aspect -video.blit_timesync 0 -video.frameskip 1 -sound 0 -md.videoip 0 -md.xscale 1.5 -md.yscale 1.5 -md.input.port1 gamepad6 -md.input.port1.gamepad6.up 'keyboard 0x0 82' -md.input.port1.gamepad6.down 'keyboard 0x0 81' -md.input.port1.gamepad6.left 'keyboard 0x0 80' -md.input.port1.gamepad6.right 'keyboard 0x0 79' -md.input.port1.gamepad6.start 'keyboard 0x0 40' -md.input.port1.gamepad6.a 'keyboard 0x0 4' -md.input.port1.gamepad6.b 'keyboard 0x0 29' -md.input.port1.gamepad6.c 'keyboard 0x0 27' -md.input.port1.gamepad6.x 'keyboard 0x0 20' -md.input.port1.gamepad6.y 'keyboard 0x0 22' -md.input.port1.gamepad6.z 'keyboard 0x0 26' -md.input.port1.gamepad6.mode 'keyboard 0x0 43' "$2" ;;
SNES) exec "$dir/mednafen" -force_module snes_faust -video.driver softfb -video.fs 1 -snes_faust.stretch aspect -video.blit_timesync 0 -video.frameskip 1 -sound 0 -snes_faust.videoip 0 -snes_faust.xscale 1.5 -snes_faust.yscale 1.5 -snes_faust.input.port1 gamepad -snes_faust.renderer mt -snes_faust.input.port1.gamepad.up 'keyboard 0x0 82' -snes_faust.input.port1.gamepad.down 'keyboard 0x0 81' -snes_faust.input.port1.gamepad.left 'keyboard 0x0 80' -snes_faust.input.port1.gamepad.right 'keyboard 0x0 79' -snes_faust.input.port1.gamepad.start 'keyboard 0x0 40' -snes_faust.input.port1.gamepad.a 'keyboard 0x0 27' -snes_faust.input.port1.gamepad.b 'keyboard 0x0 29' -snes_faust.input.port1.gamepad.select 'keyboard 0x0 43' -snes_faust.input.port1.gamepad.x 'keyboard 0x0 22' -snes_faust.input.port1.gamepad.y 'keyboard 0x0 4' -snes_faust.input.port1.gamepad.l 'keyboard 0x0 20' -snes_faust.input.port1.gamepad.r 'keyboard 0x0 26' "$2" ;;
*) exit 2 ;;
esac
