#!/bin/sh
set -eu
cd /w/linux-6.1.176
wget -q -O arch/arm/mach-milbeaut/z50-stages.c http://10.0.2.2:8000/z50-stages.c
wget -q -O /w/apply.py http://10.0.2.2:8000/apply.py
wget -q -O /w/dwc3-z50.py http://10.0.2.2:8000/dwc3-z50.py && python3 /w/dwc3-z50.py drivers/usb/dwc3/gadget.c
git add -A && git commit -qm "z50: r14 dwc3 in/out endpoints + heartbeat"
export ARCH=arm CROSS_COMPILE=arm-none-eabi- KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=builder KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-11-20T00:00:00Z
wget -q -O /w/z50k/kernel/z50-sapp.config http://10.0.2.2:8000/z50-sapp.config
make -s O=out allnoconfig KCONFIG_ALLCONFIG=/w/z50k/kernel/z50-sapp.config
for f in $(grep -v "^#" /w/z50k/kernel/z50-sapp.config | grep =y | cut -d= -f1); do grep -q "^$f=y" out/.config || echo "MISSING $f"; done
rm -f out/arch/arm/boot/zImage
make -s O=out -j8 zImage
test -f out/arch/arm/boot/zImage
git diff fb0616a > /w/z50-stage-led.patch
cd /w && rm -rf rel bundle && wget -q -O- http://10.0.2.2:8000/rel.tar | tar xf -
cp /w/z50-stage-led.patch /w/rel/
python3 /w/rel/release.py sapp2 /w/rel/sapp/sapp1-layout.json /w/bundle /w/linux-6.1.176/out "linux-6.1.176.tar.xz sha256 aa19772dba40e9737356c00d0671cdedbe26cc895eff062868f0a1f688ae44f6"
cp /w/z50-stage-led.patch /w/linux-6.1.176/out/System.map /w/bundle/
grep -o 'simple-framebuffer' /w/bundle/board.dts
tar cf /w/bundle.tar -C /w bundle
curl -s -T /w/bundle.tar http://10.0.2.2:8000/bundle.tar && echo UPLOADED
