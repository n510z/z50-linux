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
echo "=== 1. FIND ANY MISSING .o FILES FROM ALL .built-in.a.cmd ==="
MISSING=$(python3 - <<'PYEOF'
import os, re
from pathlib import Path
out = Path("/w/linux3-out")
missing = []
for cmd in out.rglob(".built-in.a.cmd"):
    txt = cmd.read_text(errors="ignore")
    d = cmd.parent
    # Extract cmd_.../built-in.a := ... printf ".../%s " <list> | xargs ...
    m = re.search(r'printf\s+"([^"]+)"\s+([^|]+)\|', txt)
    if not m:
        continue
    fmt = m.group(1)
    prefix = fmt.split("%s")[0]
    for tok in m.group(2).split():
        p = Path(prefix + tok)
        if not p.is_absolute():
            p = out / p
        if str(p).endswith(".o") and not p.exists():
            rel = str(p.relative_to(out))
            missing.append(rel)
missing = sorted(set(missing))
print(" ".join(missing))
PYEOF
)
echo "Missing .o count: $(echo "$MISSING" | wc -w)"
echo "Missing: $MISSING"
if [ -n "$MISSING" ]; then
    time make -C "$SRC" O="$OUT" -j3 $MISSING
fi

echo "=== 2. REBUILD built-in.a & vmlinux.a ==="
rm -f built-in.a vmlinux.a
printf "./%s " init/built-in.a usr/built-in.a arch/arm/built-in.a arch/arm/mach-milbeaut/built-in.a kernel/built-in.a certs/built-in.a mm/built-in.a fs/built-in.a ipc/built-in.a security/built-in.a crypto/built-in.a block/built-in.a io_uring/built-in.a arch/arm/lib/built-in.a lib/built-in.a drivers/built-in.a sound/built-in.a net/built-in.a virt/built-in.a | xargs arm-none-eabi-ar cDPrST built-in.a
arm-none-eabi-ar cDPrST vmlinux.a ./built-in.a
FIRST=$(arm-none-eabi-ar t vmlinux.a | sed -n 1p)
HEADS=$(arm-none-eabi-ar t vmlinux.a | grep -F -f "$SRC/scripts/head-object-list.txt" || true)
if [ -n "$HEADS" ]; then
    arm-none-eabi-ar mPiT "$FIRST" vmlinux.a $HEADS
fi
echo "vmlinux.a object count: $(arm-none-eabi-ar t vmlinux.a | wc -l)"

echo "=== 3. DIRECT LINK vmlinux.o -> vmlinux -> Image ==="
rm -f vmlinux.o vmlinux arch/arm/boot/Image System.map
export srctree="$SRC" objtree="$OUT" SRCARCH=arm VPATH="$SRC" CONFIG_SHELL=/bin/sh MAKE=make AWK=awk PERL=perl PYTHON3=python3
export KBUILD_LDS=arch/arm/kernel/vmlinux.lds
export KBUILD_VMLINUX_LIBS="arch/arm/lib/lib.a lib/lib.a arch/arm/lib/built-in.a"
[ -f arch/arm/lib/built-in.a ] || export KBUILD_VMLINUX_LIBS="arch/arm/lib/lib.a lib/lib.a"
export LDFLAGS_vmlinux="--no-undefined -X --pic-veneer --build-id=sha1"
export KBUILD_LDFLAGS="-EL"
export LINUXINCLUDE="-I$SRC/arch/arm/include -I./arch/arm/include/generated -I$SRC/include -I./include -I$SRC/arch/arm/include/uapi -I./arch/arm/include/generated/uapi -I$SRC/include/uapi -I./include/generated/uapi -include $SRC/include/linux/compiler-version.h -include $SRC/include/linux/kconfig.h"
GCC_INC=$(arm-none-eabi-gcc -print-file-name=include)
export KBUILD_CFLAGS="-std=gnu11 -fshort-wchar -D__KERNEL__ -D__LINUX_ARM_ARCH__=7 -mlittle-endian -mabi=aapcs-linux -march=armv7-a -msoft-float -O2 -fno-PIE -isystem $GCC_INC"
export KBUILD_AFLAGS="-D__ASSEMBLY__ -D__LINUX_ARM_ARCH__=7 -mlittle-endian -mabi=aapcs-linux -march=armv7-a -msoft-float -fno-PIE"
export KBUILD_AFLAGS_KERNEL=""
export KBUILD_CFLAGS_KERNEL=""
export KBUILD_USERCFLAGS=""
export KBUILD_CPPFLAGS="-D__KERNEL__"
export NOSTDINC_FLAGS="-nostdinc"

time make -f "$SRC/scripts/Makefile.vmlinux_o" VPATH="$SRC" KBUILD_VERBOSE=0
time make -f "$SRC/scripts/Makefile.vmlinux" VPATH="$SRC" KBUILD_VERBOSE=0
arm-none-eabi-objcopy -O binary -R .comment -S vmlinux arch/arm/boot/Image

echo "=== 4. VERIFY NEW SYMBOLS & NEW STRINGS IN Image ==="
grep -E ' (z50_h264_probe|z50_h264_isr|z50_gevg_probe|z50_gevg_blit_nv12_to_lcd|z50_ensure_clksel_4k|z50_usb_poller)$' "$OUT/System.map"
strings "$OUT/arch/arm/boot/Image" | grep -E 'GEVG submit rejected|GEVG blit timeout|/media/Card/H09TABLE.BIN' | head -n 5
ls -la "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/INITRD.GZ
sha256sum "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/INITRD.GZ

echo "=== 5. PACK BOOTLOADER WITH NEW Image + NEW INITRD.GZ ==="
python3 /tmp/pack/pack_linux3_stage2.py
cp "$OUT/arch/arm/boot/Image" /tmp/linux3-boot/Image
cp "$OUT/System.map" /tmp/linux3-boot/System.map
tar cf /tmp/linux3-v2-all.tar -C /tmp/linux3-boot Image System.map INITRD.GZ LNXSTG_BASE.BIN SAPP_BASE.BIN boot_info.json
curl --fail -s -T /tmp/linux3-v2-all.tar "$BASE/up/linux3-v2-all.tar"
echo "LINUX3_V2_DIRECT_LINK_OK"
