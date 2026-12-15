#!/bin/sh
set -eu
export LC_ALL=C PATH=/usr/bin:/bin:/usr/sbin:/sbin
export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z
root=$PWD
src=/w/r76-src
out=/w/linux3-out
[ -s "$root/kit/sources.tar.gz" ] || { echo "Missing Windows mount or sources"; exit 2; }
[ "$(arm-none-eabi-gcc -dumpfullversion)" = 16.1.0 ]
jobs=$(nproc)
if [ "$1" -gt 0 ]; then jobs=$1; fi
echo "CPU_THREADS=$jobs"
grep MemTotal /proc/meminfo
if [ ! -e /w/.linux4-ready ]; then
  echo "EXTRACT"
  mkdir -p /w
  tar -xzf "$root/kit/sources.tar.gz" -C /
  [ -s "$src/Makefile" ] && [ -s "$out/.config" ] && [ -s "$out/drivers/soc/z50_h264_linux3.o" ] || exit 3
  sync
  touch /w/.linux4-ready
fi
cd "$out"
cmp "$root/boot/kernel-linux3.config" .config || { echo "Config mismatch"; exit 4; }
for f in z50_h264_linux3.c z50_banks.h z50_media_uapi.h z50_pcm_dma.c z50_pcm_core.h; do
  if ! cmp -s "$root/kernel/$f" "$src/drivers/soc/$f"; then
    cp "$root/kernel/$f" "$src/drivers/soc/$f"
    echo "Changed $f"
  fi
done
grep -qxF 'obj-y += z50_pcm_dma.o' "$src/drivers/soc/Makefile" || printf '\nobj-y += z50_pcm_dma.o\n' >> "$src/drivers/soc/Makefile"
cc -O2 -std=c11 -Wall -Wextra -Wno-missing-field-initializers "$root/kernel/test_ring.c" -o /tmp/ring33b
/tmp/ring33b
echo "CACHED=$(find . -type f -name '*.o' -size +0c | wc -l)"
if [ -s "$out/arch/arm/boot/Image" ]; then echo INCREMENTAL; fi
cd "$src"
make O="$out" -j"$jobs" Image
cd "$out"
grep -q ' z50pcm_probe$' System.map || { echo 'DMA driver missing'; exit 5; }
test -s drivers/soc/z50_pcm_dma.o
echo PCM33B_KERNEL_LINKED
for f in .config System.map arch/arm/boot/Image drivers/soc/z50_h264_linux3.o drivers/soc/z50_pcm_dma.o; do
  [ -s "$f" ]
  cp "$f" "$root/runs/v4z/$(basename "$f").part"
done
sync
echo "OBJECTS=$(find . -type f -name '*.o' -size +0c | wc -l)"
echo "KERNEL_SHA=$(sha256sum arch/arm/boot/Image | cut -d' ' -f1)"
echo "KERNEL_OK"
