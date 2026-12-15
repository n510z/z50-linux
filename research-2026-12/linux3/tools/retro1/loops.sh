#!/bin/sh
export LD_LIBRARY_PATH=/test/lib HOME=/tmp MEDNAFEN_HOME=/tmp/med SDL_VIDEODRIVER=x11 SDL_RENDER_DRIVER=software DISPLAY=:0
mkdir /tmp/med
Xvfb :0 -screen 0 720x480x24 -nolisten tcp -extension GLX -displayfd 3 3>/tmp/ready &
for n in $(seq 1 80); do [ -s /tmp/ready ] && break; sleep .25; done
sh /test/loops.sh
