# Run outside the chroot, with no inherited pipes from mount.sh.
# Only the selected Bluetooth gamepad is visible to the desktop. Do not
# bind /dev/input as a directory, or accept a device path from the UI.
(
    padroot=/run/z50-x/root
    node=$padroot/dev/z50pad
    active=$padroot/run/user/1000/retro-active
    current=
    $B touch "$node" || exit 0
    while [ -d "$padroot/run/user/1000" ]; do
        target=
        if [ -f "$active" ]; then
            for dev in /sys/class/input/event*/device; do
                [ -r "$dev/id/bustype" ] || continue
                read -r bus <"$dev/id/bustype" || continue
                [ "$bus" = 0005 ] || continue
                read -r title <"$dev/name" || continue
                case "$title" in
                    *[Kk]eyboard*|*[Mm]ouse*|*[Cc]onsumer*|*[Mm]otion*) continue ;;
                    *8[Bb]it[Dd][Oo]*|*Xbox*Controller*|*Pro\ Controller*) ;;
                    *) continue ;;
                esac
                read -r abs <"$dev/capabilities/abs" || continue
                [ "$abs" != 0 ] || continue
                ev=${dev%/device}
                candidate=/dev/input/${ev##*/}
                [ -c "$candidate" ] || continue
                target=$candidate
                break
            done
        fi
        if [ "$current" != "$target" ]; then
            if [ -n "$current" ]; then
                $B chmod 600 "$node" 2>/dev/null || true
                $B chown 0:0 "$node" 2>/dev/null || true
                $B umount -l "$node" || exit 0
                current=
            fi
            if [ -n "$target" ] && $B mount -o bind "$target" "$node"; then
                current=$target
                $B chown 0:1000 "$node" && $B chmod 640 "$node" || $B umount -l "$node"
            fi
        fi
        if [ -f "$active" ]; then $B sleep 1; else $B sleep 3; fi
    done
) </dev/null >/dev/null 2>&1 &
