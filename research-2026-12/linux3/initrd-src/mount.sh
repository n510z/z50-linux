#!/bin/sh
# The kernel and initrd specify the digest. The SD supplies the read-only image.
set -eu
B=/bin/busybox
$B ip link set dev lo up
base=/run/z50-x
root=$base/root
$B mkdir -p "$base"
# The upper layer only holds session state (settings, XDG_RUNTIME_DIR with
# the Xvfb framebuffer and small caches), so 32m is enough this boot.
$B mount -t tmpfs -o size=32m,mode=0755 tmpfs "$base"
$B mkdir -p "$base/lower" "$base/upper" "$base/work" "$root"
if [ -b "$1" ]; then flags=ro; else flags=loop,ro; fi
$B mount -t squashfs -o "$flags" "$1" "$base/lower"
lower=$base/lower
apps=${2:-/etc/z50-desktop/apps.sfs}
if [ -f "$apps" ]; then
    $B mkdir -p "$base/apps"
    $B mount -t squashfs -o loop,ro "$apps" "$base/apps"
    lower=$base/apps:$lower
fi
$B mount -t overlay overlay -o "lowerdir=$lower,upperdir=$base/upper,workdir=$base/work" "$root"
cd "$root"
$B mkdir -p dev/pts dev/shm proc sys tmp/.X11-unix run/user/1000 run/z50-control tmp home/desktop opt/z50
$B chmod 1777 tmp tmp/.X11-unix dev/shm
$B chmod 700 run/user/1000
$B chown 1000:1000 run/user/1000
$B mount -t proc -o nosuid,nodev,noexec proc proc
$B mount -t sysfs -o ro,nosuid,nodev,noexec sysfs sys
$B mount -t devpts -o newinstance,ptmxmode=0666,mode=0620,gid=5 devpts dev/pts
$B ln -sf pts/ptmx dev/ptmx
for node in null zero full random urandom tty; do
    $B touch "dev/$node"
    $B mount -o bind "/dev/$node" "dev/$node"
done
for node in z50-h264 z50-gevg; do
    if [ -c "/dev/$node" ]; then
        $B touch "dev/$node"
        $B mount -o bind "/dev/$node" "dev/$node"
        $B chmod 666 "dev/$node" 2>/dev/null || true
    fi
done
$B ln -sf /proc/self/fd dev/fd
$B cp /etc/z50-desktop/input /etc/z50-desktop/quick opt/z50/
$B chmod 755 opt/z50/input opt/z50/quick
for name in keys media reader vlc-lite surf; do
    $B cp "/etc/z50-desktop/$name" "opt/z50/$name"
    $B chmod 755 "opt/z50/$name"
done
if [ -f /etc/z50-desktop/movie ]; then
    $B cp /etc/z50-desktop/movie opt/z50/
    $B chmod 755 opt/z50/movie
else
    $B cp opt/z50/vlc-lite opt/z50/media
fi
$B cp /etc/z50-desktop/jwmrc /etc/z50-desktop/wallpaper.jpg opt/z50/
# Optional browser, verified in a private copy before extraction. No boot dependency.
if [ -f /run/z50-log/SURF4V.TGZ ]; then
    if $B dd if=/run/z50-log/SURF4V.TGZ of=/run/surf-copy.tgz bs=65536 count=31 2>/dev/null &&
       echo '4fb8d52310db970c88fc7214c92de69ab1724ab37356c6188cb74c775c4ec475  /run/surf-copy.tgz' | $B sha256sum -c - &&
       $B tar -xzf /run/surf-copy.tgz; then
        echo stage=desktop.browser-ready
    else
        echo stage=desktop.browser-fallback
        $B rm -f usr/bin/netsurf-gtk
    fi
    $B rm -f /run/surf-copy.tgz
fi
$B cp /etc/z50-desktop/*.py /etc/z50-desktop/session.sh /etc/z50-desktop/launch.sh opt/z50/
if [ -f /etc/z50-desktop/startup-pages.json ]; then
    $B cp /etc/z50-desktop/startup-pages.json opt/z50/
fi
$B mkfifo -m 600 run/user/1000/pointer
$B chown 1000:1000 run/user/1000/pointer
$B mkdir -p run/net
# DHCP replaces resolv.conf atomically. Expose just the periodically copied resolver file.
$B rm -f etc/resolv.conf
$B ln -s /run/net/resolv.conf etc/resolv.conf
$B chmod 755 run/net
$B chmod 1777 tmp
if [ -f /etc/z50-desktop/bluetoothd ]; then
    $B mkdir -p run/dbus var/lib/z50-private/bluetooth etc/bluetooth
    $B chmod 700 var/lib/z50-private
    $B ln -s z50-private/bluetooth var/lib/bluetooth
    $B cp /etc/z50-desktop/bt-bus.conf etc/bluetooth/bus.conf
    $B cp /etc/z50-desktop/bluetoothd opt/z50/bluetoothd
    $B chmod 755 opt/z50/bluetoothd
    if [ -c /dev/uhid ]; then
        $B touch dev/uhid
        $B mount -o bind /dev/uhid dev/uhid
    fi
else
    $B sed -i '/launch\.sh bt/d' opt/z50/jwmrc
fi
if [ -f "$apps" ]; then
    if [ ! -e /run/z50-home-skip ] && $B sh /etc/z50-desktop/bluetooth-store.sh home; then
        echo 'stage=desktop.home-persistent'
    else
        echo 'stage=desktop.home-temporary' >&2
        $B chown 1000:1000 home/desktop
        $B chmod 700 home/desktop
    fi
    $B mkdir -p run/user/1000/cache
    $B chown 1000:1000 run/user/1000/cache
    $B mount -t tmpfs -o size=64m,mode=0700,uid=1000,gid=1000,nosuid,nodev tmpfs run/user/1000/cache
    for app in wifi bt; do
        case "$app" in
            wifi) title=Wi-Fi; icon=network-wireless ;;
            bt) [ -f opt/z50/bluetooth.py ] || continue; title=Bluetooth; icon=bluetooth ;;
        esac
        $B printf '%s\n' '[Desktop Entry]' Type=Application "Name=$title" "Icon=$icon" \
            "Exec=sh /opt/z50/launch.sh $app" 'Categories=Settings;X-XFCE-SettingsDialog;X-XFCE-HardwareSettings;' \
            > "usr/share/applications/z50-$app.desktop"
    done
else
    $B sed -i '/launch\.sh settings/d; /launch\.sh files/d' opt/z50/jwmrc
fi
if [ -x usr/bin/vlc ]; then
    if [ -f /etc/z50-desktop/yt.sha256 ] && [ -f /run/z50-log/YT101.ZIP ]; then
        $B cp /etc/z50-desktop/yt.sha256 opt/z50/
        $B touch opt/z50/yt-source.zip
        $B mount -o bind /run/z50-log/YT101.ZIP opt/z50/yt-source.zip
        $B mount -o remount,bind,ro,nosuid,nodev,noexec opt/z50/yt-source.zip
    else
        $B sed -i '/youtube\.py/d' opt/z50/jwmrc
    fi
    $B mkdir -p media/Card etc/xdg
    for item in /run/z50-log/*; do
        name=${item##*/}
        case "$name" in
            Z50LINUX|*backup*|'System Volume Information'|NIKON) continue ;;
        esac
        dest=media/Card/$name
        if [ -d "$item" ]; then
            $B mkdir -p "$dest"
        else
            case "$name" in
                *.[mM][pP]4|*.[mM][oO][vV]|*.[mM][kK][vV]|*.[aA][vV][iI]|*.[mM]4[vVaA]|*.[wW][eE][bB][mM]|*.[mM][pP]3|*.[wW][aA][vV]|*.[fF][lL][aA][cC]) ;;
                *) continue ;;
            esac
            $B touch "$dest"
        fi
        $B mount -o bind "$item" "$dest"
        $B mount -o remount,bind,ro,nosuid,nodev,noexec "$dest"
    done
    $B cat > usr/share/applications/z50-vlc.desktop <<'EOF'
[Desktop Entry]
Type=Application
Name=Z50 Video
Icon=vlc
Exec=/opt/z50/media %f
Categories=AudioVideo;Player;
MimeType=video/mp4;video/quicktime;video/x-matroska;video/x-msvideo;video/webm;audio/mpeg;audio/flac;audio/x-wav;
EOF
    {
        echo '[Default Applications]'
        for mime in video/mp4 video/quicktime video/x-matroska video/x-msvideo video/vnd.avi video/avi video/webm audio/mpeg audio/flac audio/x-wav; do
            echo "$mime=z50-vlc.desktop;"
        done
    } > etc/xdg/mimeapps.list
else
    $B sed -i '/label="VLC media player"/d; /youtube\.py/d; /lcd_video\.py/d' opt/z50/jwmrc
fi
