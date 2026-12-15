#!/bin/sh
set -eu
BASE="http://10.0.2.2:8088"
SRC="/w/linux-6.1.176"
OUT="/w/linux3-out"

echo "=== 1. INSTALLING TOOLCHAIN + GO & BUILDING OPTIMIZED /init ==="
grep -q community /etc/apk/repositories || sed 's#/main#/community#' /etc/apk/repositories | head -1 >> /etc/apk/repositories
apk update -q
apk add -q build-base gcc-arm-none-eabi binutils-arm-none-eabi bc bison flex perl openssl-dev python3 curl tar gzip go
go version

rm -rf /tmp/initrd-src && mkdir -p /tmp/initrd-src
wget -qO /tmp/initrd-src.tar "$BASE/initrd-src.tar"
tar xf /tmp/initrd-src.tar -C /tmp/initrd-src
cd /tmp/initrd-src
export GOOS=linux GOARCH=arm GOARM=7,softfloat CGO_ENABLED=0
export GOCACHE=/w/gocache
mkdir -p "$GOCACHE"
time go build -trimpath -ldflags="-s -w" -o /tmp/init .
ls -la /tmp/init
sha256sum /tmp/init

echo "=== 2. PATCHING r109 INITRD.GZ IN-PLACE (init + session.sh + mount.sh) ==="
mkdir -p /tmp/pack /tmp/linux3-boot
for f in keystone.py build_sapp.py build_sapp_recovery.py sapp_pio_log.py build_sapp_filelog.py z50_service.py build_sapp_linux.py Z50.DTB INITRD.GZ pack_linux3_stage2.py; do
    wget -qO "/tmp/pack/$f" "$BASE/pack/$f"
done

python3 - <<'PYEOF'
import gzip, hashlib
from pathlib import Path

base = gzip.decompress(Path("/tmp/pack/INITRD.GZ").read_bytes())
repl = {
    "init": Path("/tmp/init").read_bytes(),
    "etc/z50-desktop/session.sh": Path("/tmp/initrd-src/session.sh").read_text().replace("\r\n", "\n").encode(),
    "etc/z50-desktop/mount.sh": Path("/tmp/initrd-src/mount.sh").read_text().replace("\r\n", "\n").encode(),
}
seen = set()
out = bytearray()
off = 0
entries = 0
while off + 110 <= len(base):
    hdr = base[off:off+110].decode("ascii")
    assert hdr.startswith("070701"), f"bad magic at {off}"
    fsize = int(hdr[54:62], 16)
    nsize = int(hdr[94:102], 16)
    nstart = off + 110
    name = base[nstart:nstart+nsize-1].decode("utf-8", "replace")
    dstart = (nstart + nsize + 3) & ~3
    next_off = (dstart + fsize + 3) & ~3
    if name == "TRAILER!!!":
        out += base[off:nstart+nsize]
        while len(out) % 4: out.append(0)
        while len(out) % 512: out.append(0)
        break
    entries += 1
    if name in repl:
        nb = repl[name]
        newhdr = hdr[:54] + f"{len(nb):08X}" + hdr[62:]
        out += newhdr.encode("ascii") + base[nstart:nstart+nsize]
        while len(out) % 4: out.append(0)
        out += nb
        while len(out) % 4: out.append(0)
        seen.add(name)
        print(f"  REPLACED {name}: {fsize} -> {len(nb)} bytes")
    else:
        out += base[off:nstart+nsize]
        while len(out) % 4: out.append(0)
        if fsize:
            out += base[dstart:dstart+fsize]
            while len(out) % 4: out.append(0)
    off = next_off

missing = set(repl) - seen
assert not missing, f"Missing cpio entries: {missing}"
gz = gzip.compress(bytes(out), compresslevel=6)
Path("/tmp/pack/INITRD.GZ").write_bytes(gz)
Path("/tmp/linux3-boot/INITRD.GZ").write_bytes(gz)
print(f"NEW INITRD.GZ: {len(gz)} bytes, entries={entries}, sha256={hashlib.sha256(gz).hexdigest()}")
PYEOF

echo "=== 3. UPDATING KERNEL DRIVERS, SD 50MHz CLKSEL & ADAPTIVE z50usbpoll ==="
for f in z50_media_uapi.h z50_gevg_blit.h z50_gevg_blit.c z50_gevg_linux3.c z50_h264_linux3.c; do
    wget -qO "$SRC/drivers/soc/$f" "$BASE/src/$f"
done

python3 - <<'PYEOF'
p = "/w/linux-6.1.176/arch/arm/mach-milbeaut/z50-stages.c"
s = open(p).read()
# 1. Enable sd_clksel = 1 by default (0x0428100c <- 0x00110000 -> 50 MHz HS = 20.4 MiB/s!)
if "static unsigned int sd_clksel = 0;" in s:
    s = s.replace("static unsigned int sd_clksel = 0;", "static unsigned int sd_clksel = 1;", 1)
    print("Patched sd_clksel default = 1 (50 MHz HS)")
elif "static unsigned int sd_clksel = 1;" in s:
    print("sd_clksel already 1")
else:
    raise SystemExit("sd_clksel declaration not found!")

# 2. Adaptive z50_usb_poller: 20-30ms idle (0.2% CPU instead of 9.7%), 500-1000us burst after kick
old_sleep = "usleep_range(400, 800);"
new_sleep = """if (kicked_burst) {
\t\t\tkicked_burst--;
\t\t\tusleep_range(500, 1000);
\t\t} else {
\t\t\tusleep_range(20000, 30000);
\t\t}"""
if old_sleep in s:
    s = s.replace("u32 bit = BIT(Z50_USB_SPI % 32), reg = 0x200 + (Z50_USB_SPI / 32) * 4;",
                  "u32 bit = BIT(Z50_USB_SPI % 32), reg = 0x200 + (Z50_USB_SPI / 32) * 4;\n\tunsigned int kicked_burst = 0;", 1)
    s = s.replace("usb_kicks++;", "usb_kicks++;\n\t\t\tkicked_burst = 20;", 1)
    s = s.replace(old_sleep, new_sleep, 1)
    print("Patched z50_usb_poller to adaptive 20-30ms idle / 500us burst")
elif "kicked_burst" in s:
    print("z50_usb_poller already adaptive")
else:
    raise SystemExit("z50_usb_poller sleep line not found!")

open(p, "w").write(s)
PYEOF

# Enable SQUASHFS_XATTR cleanly
if ! grep -qx 'CONFIG_SQUASHFS_XATTR=y' "$OUT/.config"; then
    sed -i 's/^# CONFIG_SQUASHFS_XATTR is not set/CONFIG_SQUASHFS_XATTR=y/' "$OUT/.config"
    grep -qx 'CONFIG_SQUASHFS_XATTR=y' "$OUT/.config" || echo 'CONFIG_SQUASHFS_XATTR=y' >> "$OUT/.config"
fi

echo "=== 4. INCREMENTAL KERNEL BUILD (-j3) ==="
export ARCH=arm CROSS_COMPILE=arm-none-eabi-
export KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=linux3 KBUILD_BUILD_VERSION=2
export KBUILD_BUILD_TIMESTAMP=2026-12-10T05:00:00Z
make -C "$SRC" O="$OUT" olddefconfig
time make -C "$SRC" O="$OUT" -j3 Image

echo "=== 5. VERIFYING SYMBOLS & PACKING BOOTLOADER ==="
grep -E ' (z50_h264_probe|z50_h264_isr|z50_gevg_probe|z50_gevg_blit_nv12_to_lcd|z50_ensure_clksel_4k)$' "$OUT/System.map"
ls -la "$OUT/arch/arm/boot/Image"
sha256sum "$OUT/arch/arm/boot/Image"

python3 /tmp/pack/pack_linux3_stage2.py
cp "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/Image
cp "$OUT/System.map" /tmp/linux3-boot/System.map
tar cf /tmp/linux3-v2-all.tar -C /tmp/linux3-boot Image System.map INITRD.GZ LNXSTG_BASE.BIN SAPP_BASE.BIN boot_info.json
curl --fail -s -T /tmp/linux3-v2-all.tar "$BASE/up/linux3-v2-all.tar"
echo "LINUX3_V2_ALL_UPLOADED_OK"
