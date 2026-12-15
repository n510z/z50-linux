#!/bin/sh
set -eu
BASE="http://10.0.2.2:8088"
SRC="/w/linux-6.1.176"
OUT="/w/linux3-out"

export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z

echo "=== 1. COMPILE ONLY THE 3 MODIFIED drivers/soc/*.o FILES ==="
time make -C "$SRC" O="$OUT" -j3 \
    drivers/soc/z50_gevg_blit.o \
    drivers/soc/z50_gevg_linux3.o \
    drivers/soc/z50_h264_linux3.o

echo "=== 2. VERIFY ALL 4 UPDATED .o FILES ==="
ls -la "$OUT/arch/arm/mach-milbeaut/z50-stages.o" \
       "$OUT/drivers/soc/z50_gevg_blit.o" \
       "$OUT/drivers/soc/z50_gevg_linux3.o" \
       "$OUT/drivers/soc/z50_h264_linux3.o"

echo "=== 3. REBUILD vmlinux.a (FROM EXISTING built-in.a) & LINK vmlinux + Image ==="
cd "$OUT"
# Check if built-in.a files are thin archives referencing the .o files directly
file "$OUT/drivers/soc/built-in.a" "$OUT/vmlinux.a" "$OUT/arch/arm/mach-milbeaut/built-in.a"
# Rebuild vmlinux.a from the exact existing built-in.a list if needed, then link vmlinux
if [ -f "$OUT/.vmlinux.a.cmd" ]; then
    echo "--- .vmlinux.a.cmd ---"
    cat "$OUT/.vmlinux.a.cmd" | head -c 400; echo
fi
rm -f "$OUT/vmlinux.o" "$OUT/vmlinux" "$OUT/arch/arm/boot/Image"
# Use GNU make -t? NO! Just tell make that vmlinux.a is up-to-date? Wait: thin archive vmlinux.a ALREADY references all .o files by path!
# Verify whether our 4 updated symbols are inside vmlinux.a right now:
arm-none-eabi-nm "$OUT/vmlinux.a" | grep -E ' (z50_h264_probe|z50_gevg_blit_nv12_to_lcd|z50_usb_poller)$' | head -n 10

# Rebuild vmlinux.o -> vmlinux -> Image using exact Kbuild rules (skipping subdirs via -o vmlinux.a!)
time make -C "$SRC" O="$OUT" -o vmlinux.a -o built-in.a vmlinux
time make -C "$SRC" O="$OUT" -o vmlinux arch/arm/boot/Image

echo "=== 4. VERIFY NEW SYMBOLS & STRINGS IN Image ==="
grep -E ' (z50_h264_probe|z50_h264_isr|z50_gevg_probe|z50_gevg_blit_nv12_to_lcd|z50_ensure_clksel_4k)$' "$OUT/System.map"
strings "$OUT/arch/arm/boot/Image" | grep -E 'GEVG submit rejected|GEVG blit timeout|/media/Card/H09TABLE.BIN' | head -n 5
ls -la "$OUT/arch/arm/boot/Image"
sha256sum "$OUT/arch/arm/boot/Image"

echo "=== 5. PACK BOOTLOADER WITH NEW Image + NEW INITRD.GZ ==="
python3 /tmp/pack/pack_linux3_stage2.py
cp "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/Image
cp "$OUT/System.map" /tmp/linux3-boot/System.map
tar cf /tmp/linux3-v2-all.tar -C /tmp/linux3-boot Image System.map INITRD.GZ LNXSTG_BASE.BIN SAPP_BASE.BIN boot_info.json
curl --fail -s -T /tmp/linux3-v2-all.tar "$BASE/up/linux3-v2-all.tar"
echo "LINUX3_V2_LINK_AND_PACK_OK"
