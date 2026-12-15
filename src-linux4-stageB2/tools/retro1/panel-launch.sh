# Coalesce launches during boot, then wake the GTK loop with an inotify event.
case "$1" in
    panels33|wifi|bt)
        target="$XDG_RUNTIME_DIR/panels33"
        mkdir -p "$target"
        if [ "$1" != panels33 ]; then : > "$target/$1"; fi
        exec 8>"$XDG_RUNTIME_DIR/panels33.lock"
        flock -n 8 || exit 0
        exec python3 -B /opt/z50/bluetooth.py --panels33 >>"$XDG_RUNTIME_DIR/panels33.log" 2>&1
        ;;
esac
