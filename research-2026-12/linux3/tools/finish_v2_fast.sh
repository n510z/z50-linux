#!/bin/sh
set -eu
BASE="http://10.0.2.2:8088"
SRC="/w/linux-6.1.176"
OUT="/w/linux3-out"

echo "=== 1. REVERTING COSMETIC SQUASHFS_XATTR & RESTORING MTIME SO 1500 CACHED .o FILES STAY VALID ==="
sed -i 's/^CONFIG_SQUASHFS_XATTR=y/# CONFIG_SQUASHFS_XATTR is not set/' "$OUT/.config"
sed -i '/CONFIG_SQUASHFS_XATTR/d' "$OUT/include/config/auto.conf" "$OUT/include/generated/autoconf.h" 2>/dev/null || true
rm -f "$OUT/include/config/SQUASHFS_XATTR" 2>/dev/null || true

# Backdate generated config headers prior to the cached Dec 10 02:21 .o timestamps
for f in "$OUT/.config" \
         "$OUT/include/config/auto.conf" \
         "$OUT/include/config/auto.conf.cmd" \
         "$OUT/include/generated/autoconf.h" \
         "$OUT/include/generated/bounds.h" \
         "$OUT/include/generated/asm-offsets.h" \
         "$OUT/include/generated/utsrelease.h" \
         "$OUT/include/generated/compile.h" \
         "$OUT/include/generated/timeconst.h" \
         "$OUT/scripts/mod/modpost"; do
    [ -e "$f" ] && touch -t 202612092300 "$f"
done

# Ensure our 4 modified files ARE recompiled cleanly
touch "$SRC/drivers/soc/z50_gevg_blit.h" \
      "$SRC/drivers/soc/z50_gevg_blit.c" \
      "$SRC/drivers/soc/z50_gevg_linux3.c" \
      "$SRC/drivers/soc/z50_h264_linux3.c" \
      "$SRC/arch/arm/mach-milbeaut/z50-stages.c"

echo "=== 2. FAST INCREMENTAL BUILD (ONLY 4 FILES + LINK Image) ==="
export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z
time make -C "$SRC" O="$OUT" -j3 Image

echo "=== 3. VERIFYING SYMBOLS & PACKING BOOTLOADER WITH NEW INITRD.GZ ==="
grep -E ' (z50_h264_probe|z50_h264_isr|z50_gevg_probe|z50_gevg_blit_nv12_to_lcd|z50_ensure_clksel_4k)$' "$OUT/System.map"
ls -la "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/INITRD.GZ /tmp/pack/INITRD.GZ
sha256sum "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/INITRD.GZ

python3 /tmp/pack/pack_linux3_stage2.py
cp "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/Image
cp "$OUT/System.map" /tmp/linux3-boot/System.map
tar cf /tmp/linux3-v2-all.tar -C /tmp/linux3-boot Image System.map INITRD.GZ LNXSTG_BASE.BIN SAPP_BASE.BIN boot_info.json
curl --fail -s -T /tmp/linux3-v2-all.tar "$BASE/up/linux3-v2-all.tar"
echo "LINUX3_V2_FAST_UPLOADED_OK"
