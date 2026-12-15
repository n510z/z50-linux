#!/bin/sh
set -eu
BASE="http://10.0.2.2:8088"
SRC="/w/linux-6.1.176"
OUT="/w/linux3-out"

export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export CC=arm-none-eabi-gcc LD=arm-none-eabi-ld AR=arm-none-eabi-ar NM=arm-none-eabi-nm
export OBJCOPY=arm-none-eabi-objcopy OBJDUMP=arm-none-eabi-objdump READELF=arm-none-eabi-readelf STRIP=arm-none-eabi-strip
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z

cd "$OUT"
echo "=== 1. CHECK ./built-in.a & vmlinux.a ==="
echo "built-in.a entries: $(arm-none-eabi-ar t ./built-in.a | wc -l)"
cat .built-in.a.cmd
echo ""
# Check kernel/time/jiffies.o
ls -la kernel/time/jiffies.o kernel/built-in.a
# Re-run exact .built-in.a.cmd command if needed
for sub in kernel/built-in.a mm/built-in.a fs/built-in.a drivers/built-in.a drivers/soc/built-in.a arch/arm/mach-milbeaut/built-in.a; do
    echo "  $sub: $(arm-none-eabi-ar t "$sub" 2>/dev/null | wc -l) entries"
done
# Verify vmlinux.o symbols
echo "jiffies_64 in vmlinux.a: $(arm-none-eabi-nm vmlinux.a 2>/dev/null | grep -w jiffies_64 | head -n 3)"
echo "jiffies_64 in kernel/built-in.a: $(arm-none-eabi-nm kernel/built-in.a 2>/dev/null | grep -w jiffies_64 | head -n 3)"
