"""Embed an ARM launcher in the desktop scripts, leave the emulator on SD."""
from pathlib import Path
import base64,hashlib,shlex,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from config import options

def desktop_games(menu):
    import xml.etree.ElementTree as ET
    start=menu.index('  <Tray x="12" y="334"')
    end=menu.index('  <Tray x="0" y="-1"',start)
    trays=ET.fromstring('<layout>'+menu[start:end]+'</layout>')
    assert len(trays)==3
    play=ET.SubElement(trays,'Tray',dict(y="334",height="68",layer="below"))
    ET.SubElement(play,'TrayButton',dict(icon="/usr/share/icons/Adwaita/48x48/devices/input-gaming.png")).text="exec:/opt/z50/retro"
    items=[]
    for i,(tray,label) in enumerate(zip(trays,["Browser","Files","Settings","Games"])):
        tray.set("x",str(8+178*i))
        tray.set("width","170")
        tray.find("TrayButton").set("label"," "+label+" ")
        items.append("  "+ET.tostring(tray,encoding="unicode").strip())
    result=menu[:start]+"\n".join(items)+"\n"+menu[end:]
    assert len(ET.fromstring(result).findall("Tray"))==5
    if 'key="F4"' not in result:
        result=result.replace('</JWM>', '  <Key mask="A" key="F4">close</Key>\n</JWM>')
    return result

def extend(mount,menu,app,archive):
    digest=hashlib.sha256(archive).hexdigest()
    # Keep the chroot closed to capture devices. Playback needs an actual
    # working ALSA card supplied by the board driver.
    mount+="""
if [ -c /dev/snd/pcmC0D0p ] && [ -c /dev/snd/controlC0 ]; then
    $B mkdir -p dev/snd
    for node in pcmC0D0p controlC0; do
        $B touch "dev/snd/$node" &&
        $B mount -o bind "/dev/snd/$node" "dev/snd/$node" &&
        $B chown 0:1000 "dev/snd/$node" &&
        $B chmod 660 "dev/snd/$node" || echo "stage=audio.bind-failed $node" >&2
    done
fi
"""

    assert app[:5]==b'\x7fELF\x01' and app[18:20]==b'\x28\x00'
    menu=menu.replace('    <Program label="Browser">','    <Program label="Retro · NES / Sega / SNES">/opt/z50/retro</Program>\n    <Program label="Browser">',1)
    assert '<Program label="Retro ' in menu
    # All SD reads and game processes run under the unprivileged desktop UID.
    play="""#!/bin/sh
set -eu
umask 077
dir=/run/user/1000/cache/retro
archive=/media/Card/RETRO/PLAYER.TGZ
export MEDNAFEN_HOME="$HOME/.local/share/z50-retro"
mkdir -p "$dir" "$MEDNAFEN_HOME"
cd "$dir"
if [ ! -x mednafen ] || [ ! -x snes25 ] || [ ! -f HASH.ok ]; then
    rm -f HASH.ok
    dd if="$archive" of=pack.gz bs=65536 count=128 2>/dev/null
    echo 'HASH  pack.gz' | sha256sum -c -
    tar -xzf pack.gz
    rm -f pack.gz
    touch HASH.ok
fi
export LD_LIBRARY_PATH="$dir/lib" SDL_VIDEODRIVER=x11 SDL_RENDER_DRIVER=software 
sound=0
export SDL_AUDIODRIVER=dummy
if [ -c /dev/snd/pcmC0D0p ] && [ -w /dev/snd/pcmC0D0p ]; then
    sound=1
    export SDL_AUDIODRIVER=alsa
fi
cd "$MEDNAFEN_HOME"
if [ "$1" = SNES ] && [ "$3" = fast ] && [ -x "$dir/snes25" ]; then
    exec "$dir/snes25" "$2"
fi
case "$1" in
""".replace('HASH',digest)
    for kind in ('NES','SEGA','SNES'):
        play+=kind+') exec "$dir/mednafen" '+shlex.join(options(kind)).replace('-sound 0','-sound "$sound"')+' "$2" ;;\n'
    play+="*) exit 2 ;;\nesac\n"
    mount+="\n# Z50 Retro is optional. The engine is only read when launching a game.\n"
    mount+="if $B base64 -d > opt/z50/retro <<'ARM_EOF'\n"+base64.encodebytes(app).decode()+"ARM_EOF\nthen\n"
    mount+="$B chmod 755 opt/z50/retro\n$B cat > opt/z50/play.sh <<'PLAYER_EOF'\n"+play+"PLAYER_EOF\n"
    # Input routing is inside the init evdev reader. No device binds across namespaces.
    mount+="else\n    $B sed -i '/label=\"Retro /d' opt/z50/jwmrc\nfi\n"
    return mount,desktop_games(menu)
