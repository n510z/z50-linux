#!/bin/busybox sh
set -eu
mkdir /run/bridge-touch-active || exit 2
trap 'rmdir /run/bridge-touch-active' EXIT
for pause in 1 2 4 8 15 30; do
 /init panel-touch | chroot /run/z50-x/root /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /usr/bin/python3 -I -S -u /tmp/touch-y.py
 sleep "$pause"
done
