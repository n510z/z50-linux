#!/bin/sh
set -eu
cd /w/linux-6.1.176
wget -q -O arch/arm/mach-milbeaut/z50-stages.c http://10.0.2.2:8000/z50-stages.c
wget -q -O /w/apply.py http://10.0.2.2:8000/apply.py
python3 -c "import sys; sys.path.insert(0,'/w'); import apply as a; from pathlib import Path; a.r5(Path('.'))"
git add -A && git commit -qm "z50: r5 global counter + per-cpu counter report"
export ARCH=arm CROSS_COMPILE=arm-none-eabi- KBUILD_BUILD_USER=z50 KBUILD_BUILD_HOST=builder KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP=2026-11-20T00:00:00Z
rm -f out/arch/arm/boot/zImage
make -s O=out -j8 zImage
test -f out/arch/arm/boot/zImage
git diff fb0616a > /w/z50-stage-led.patch
cd /w && rm -rf rel bundle && wget -q -O- http://10.0.2.2:8000/rel.tar | tar xf -
cp /w/z50-stage-led.patch /w/rel/
python3 /w/rel/release.py sapp2 /w/rel/sapp/sapp1-layout.json /w/bundle /w/linux-6.1.176/out "linux-6.1.176.tar.xz sha256 aa19772dba40e9737356c00d0671cdedbe26cc895eff062868f0a1f688ae44f6"
cp /w/z50-stage-led.patch /w/linux-6.1.176/out/System.map /w/bundle/
grep -o 'nikon,z50-global-counter' /w/bundle/board.dts
tar cf /w/bundle.tar -C /w bundle
curl -s -T /w/bundle.tar http://10.0.2.2:8000/bundle.tar && echo UPLOADED
