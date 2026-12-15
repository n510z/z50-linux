#!/bin/sh
set -eu
base=http://10.0.2.2:8000
export ARCH=arm CROSS_COMPILE=arm-none-eabi- KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=builder KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-11-22T00:00:00Z
cd /w/linux-6.1.176
if [ ! -d /w/r76-src ]; then
    git worktree add --detach /w/r76-src fb0616a
fi
cd /w/r76-src
test "$(git rev-parse --short=7 HEAD)" = fb0616a
wget -qO /tmp/r48.patch "$base/z50-stage-led.patch"
git apply --reverse --check /tmp/r48.patch 2>/dev/null || git apply /tmp/r48.patch
mkdir -p /w/r76-out
wget -qO /w/r76-out/.config "$base/kernel.config"
scripts/config --file /w/r76-out/.config -e NET -e BT -e BT_BREDR -e BT_LE
make -s O=/w/r76-out olddefconfig
for s in NET BT BT_BREDR BT_LE SMP HIGHMEM USB_G_SERIAL; do grep -qx "CONFIG_$s=y" /w/r76-out/.config; done
make O=/w/r76-out -j6 zImage
cd /w/r76-out
tar cf /tmp/r76-kernel.tar System.map .config arch/arm/boot/zImage arch/arm/boot/Image
curl -fsST /tmp/r76-kernel.tar "$base/r76-kernel.tar"
