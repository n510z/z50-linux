#!/bin/sh
set -eu
BASE="http://10.0.2.2:8088"
SRC="/w/linux-6.1.176"
OUT="/w/linux3-out"

cd "$SRC"

# 1. Fetch all linux3 upgraded drivers & config
for f in r102.config z50-linux3-perf-media.config \
         z50_media_uapi.h z50_banks.h z50_h264_regs.h z50_h264_regs.c z50_h264_linux3.c \
         z50_gevg_fill.h z50_gevg_fill.c z50_gevg_submit.h z50_gevg_submit.c \
         z50_gevg_blit.h z50_gevg_blit.c z50_gevg_linux3.c; do
    wget -qO "/tmp/$f" "$BASE/src/$f"
done

# 2. Patch z50-stages.c: SD 50 MHz High-Speed core clock (200 MHz / 4 = 50 MHz) + optional 0x0428100C CLKSEL
python3 - <<'PYEOF'
p = "/w/linux-6.1.176/arch/arm/mach-milbeaut/z50-stages.c"
c = open(p).read()
if "sd_core_hz" not in c:
    old = """static void z50_sd_clocks(void)\t/* runs from the hand-over kthread, after init memory is freed */
{
\tstruct clk_hw *hw;
\tu32 cr, caps, rate;

\twritel(readl(gate) | 7 | gate_keep, gate);\t/* stays open from here on: the driver owns the host */
\tdsb(sy);
\tcr = readl(sd + 0x220);
\tcaps = readl(sd + 0x40);
\trate = ((cr >> 8) & 0x3f) * 4000000;
\tif (!rate)
\t\trate = ((caps >> 8) & 0xff) * 1000000;
\tif (!rate)
\t\trate = 50000000;"""
    new = """static unsigned int sd_core_hz = 200000000;
module_param(sd_core_hz, uint, 0444);
static unsigned int sd_clksel = 0;
module_param(sd_clksel, uint, 0444);

static void z50_sd_clocks(void)\t/* runs from the hand-over kthread, after init memory is freed */
{
\tstruct clk_hw *hw;
\tu32 cr, caps, rate;

\twritel(readl(gate) | 7 | gate_keep, gate);\t/* stays open from here on: the driver owns the host */
\tdsb(sy);
\tif (sd_clksel) {
\t\tvoid __iomem *cs = ioremap(0x04281000, 0x20);
\t\tif (cs) {
\t\t\tu32 v = (sd_clksel == 1) ? 0x00110000u :
\t\t\t\t(sd_clksel == 2) ? 0x00120000u : 0x00100000u;
\t\t\twritel(v, cs + 0x0c);
\t\t\tdsb(sy);
\t\t\tpr_notice("z50: sd: CLKSEL 0x0428100c <- %#x (now %#x)\\n", v, readl(cs + 0x0c));
\t\t\tiounmap(cs);
\t\t}
\t}
\tcr = readl(sd + 0x220);
\tcaps = readl(sd + 0x40);
\trate = ((cr >> 8) & 0x3f) * 4000000;
\tif (!rate)
\t\trate = ((caps >> 8) & 0xff) * 1000000;
\tif (!rate)
\t\trate = clamp_val(sd_core_hz, 50000000U, 200000000U);"""
    assert old in c, "z50_sd_clocks anchor not found"
    c = c.replace(old, new, 1)
    open(p, "w").write(c)
    print("Patched z50-stages.c for SD 50 MHz HS")
else:
    print("z50-stages.c already patched")

# Silence per-packet USB debug printk spam (keeps r47/r48 fixes intact)
for path in ["/w/linux-6.1.176/drivers/usb/dwc3/gadget.c", "/w/linux-6.1.176/drivers/usb/dwc3/ep0.c"]:
    s = open(path).read()
    s2 = s.replace('pr_notice("z50: r46 ', 'pr_debug("z50: r46 ')
    s2 = s2.replace('pr_notice("z50: r47 setup ', 'pr_debug("z50: r47 setup ')
    s2 = s2.replace('pr_notice("z50: r48 End Transfer ', 'pr_debug("z50: r48 End Transfer ')
    if s2 != s:
        open(path, "w").write(s2)
        print("Silenced USB spam in", path)
PYEOF

# 3. Install linux3 H.264 & GEVG drivers into drivers/soc/
cp /tmp/z50_media_uapi.h /tmp/z50_banks.h /tmp/z50_h264_regs.h /tmp/z50_h264_regs.c /tmp/z50_h264_linux3.c \
   /tmp/z50_gevg_fill.h /tmp/z50_gevg_fill.c /tmp/z50_gevg_submit.h /tmp/z50_gevg_submit.c \
   /tmp/z50_gevg_blit.h /tmp/z50_gevg_blit.c /tmp/z50_gevg_linux3.c \
   "$SRC/drivers/soc/"

grep -qF 'z50_h264_linux3.o' "$SRC/drivers/soc/Makefile" || cat >> "$SRC/drivers/soc/Makefile" <<'EOF'
obj-y += z50_h264_regs.o z50_h264_linux3.o
obj-y += z50_gevg_fill.o z50_gevg_submit.o z50_gevg_blit.o z50_gevg_linux3.o
EOF

# 4. Merge r102.config + z50-linux3-perf-media.config
export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z

mkdir -p "$OUT"
cp /tmp/r102.config "$OUT/.config"
"$SRC/scripts/kconfig/merge_config.sh" -m -O "$OUT" "$OUT/.config" /tmp/z50-linux3-perf-media.config
make -C "$SRC" O="$OUT" olddefconfig

echo "=== VERIFYING CRITICAL CONFIG SYMBOLS ==="
for s in CC_OPTIMIZE_FOR_PERFORMANCE PREEMPT HZ_250 PERF_EVENTS HW_PERF_EVENTS \
         SQUASHFS_FILE_DIRECT SQUASHFS_DECOMP_MULTI_PERCPU SQUASHFS_ZLIB SQUASHFS_LZ4 SQUASHFS_XZ \
         MEDIA_SUPPORT VIDEO_DEV V4L2_MEM2MEM_DEV VIDEOBUF2_DMA_CONTIG \
         BRCMFMAC BRCMFMAC_SDIO BT BT_HIDP BT_HCIUART_H4 \
         EXT4_FS OVERLAY_FS EXFAT_FS BLK_DEV_LOOP USB_G_SERIAL MMC_SDHCI_MILBEAUT \
         DEBUG_FS IKCONFIG IKCONFIG_PROC Z50_STAGE_LED; do
    if grep -qx "CONFIG_${s}=y" "$OUT/.config"; then
        echo "  OK  CONFIG_${s}=y"
    else
        echo "  MISSING CONFIG_${s}!"
        grep "CONFIG_${s}" "$OUT/.config" || true
    fi
done
for s in VFP VFPv3 NEON CC_OPTIMIZE_FOR_SIZE PREEMPT_NONE; do
    grep "CONFIG_${s}" "$OUT/.config" || true
done

# 5. Compile Image (uncompressed ARM Image for direct_image=True LNXSTG)
echo "=== STARTING KERNEL BUILD (-j6) ==="
make -C "$SRC" O="$OUT" -j6 Image

echo "=== VERIFYING SYMBOLS IN SYSTEM.MAP ==="
grep -E ' (z50_h264_probe|z50_h264_isr|z50_gevg_probe|z50_gevg_blit_nv12_to_lcd|z50_ensure_clksel_4k)$' "$OUT/System.map"
ls -la "$OUT/arch/arm/boot/Image"
sha256sum "$OUT/arch/arm/boot/Image"

cd "$OUT"
tar cf /tmp/linux3-kernel.tar arch/arm/boot/Image System.map .config
curl --fail -s -T /tmp/linux3-kernel.tar "$BASE/up/linux3-kernel.tar"
echo "LINUX3_KERNEL_BUILD_SUCCESS"
