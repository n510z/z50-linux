set -eu
SRC=/w/r76-src
OUT=/w/linux3-out
cp /w/r87-sdhci-milbeaut.c "$SRC/drivers/mmc/host/sdhci-milbeaut.c"
sed -i '/^obj-y += z50_h264_platform.o/d; /^obj-y += z50_h264_regs.o$/d' "$SRC/drivers/soc/Makefile"
sed -i '317s/z50_wait_ms(200)/z50_wait_ms(20)/;319s/z50_wait_ms(300)/z50_wait_ms(30)/;321s/z50_wait_ms(1500)/z50_wait_ms(150)/' "$SRC/arch/arm/mach-milbeaut/z50-stages.c"
# 2. Patch z50-stages.c: SD 50 MHz High-Speed core clock (200 MHz / 4 = 50 MHz) + optional 0x0428100C CLKSEL
python3 - <<'PYEOF'
p = "/w/r76-src/arch/arm/mach-milbeaut/z50-stages.c"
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
for path in ["/w/r76-src/drivers/usb/dwc3/gadget.c", "/w/r76-src/drivers/usb/dwc3/ep0.c"]:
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

export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP=2026-12-10T00:00:00Z

mkdir -p "$OUT"
cp /tmp/target.config "$OUT/.config"
make -C "$SRC" O="$OUT" olddefconfig
diff -u /tmp/target.config "$OUT/.config" | head -40
make -C "$SRC" O="$OUT" -j3 drivers/soc/z50_h264_linux3.o drivers/soc/z50_h264_regs.o drivers/soc/z50_gevg_linux3.o drivers/soc/z50_gevg_blit.o
echo DRIVER_OK
make -C "$SRC" O="$OUT" -j3 Image
sha256sum "$OUT"/arch/arm/boot/Image
echo BUILD_OK
