"""Build a Z50 card kit from a source tree without modifying it.

Usage: python -I -X utf8 -u build_linux2.py --out NEW_OUTPUT_DIRECTORY [options]

Adapted from the original build_lcd_release.py: the source tree (--src,
default the pristine Z:\\proshivka\\linux2\\base) is copied to a local
scratch directory and only the copy is built from, so the tree on the
share stays pristine. Large immutable inputs (kernel, images, Wi-Fi
blobs) are read by path from --inputs-root (default Z:\\proshivka\\линукс)
and recorded with their sha256 in the kit manifest.

The kernel is NOT rebuilt in this round: the default kernel directory is
reconstructed from the r102 release files (zImage/Image/System.map/.config),
which are hash-verified against the r102 manifests first.
"""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

DEFAULT_SRC = Path(r'Z:\proshivka\linux2\base')
DEFAULT_INPUTS = Path(r'Z:\proshivka\линукс')
R102 = DEFAULT_INPUTS / 'out/linux-r102'


def meta(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def file_meta(path):
    with open(path, 'rb') as f:
        return {'bytes': os.fstat(f.fileno()).st_size, 'sha256': hashlib.file_digest(f, 'sha256').hexdigest()}


BT_UART_DTS = '''    bt_uart_clk: clock-bt-uart { compatible = "fixed-clock"; #clock-cells = <0>; clock-frequency = <100000000>; };
    bt-uart@2c090020 { compatible = "socionext,milbeaut-usio-uart"; reg = <0x2c090020 0x10>; interrupts = <0 158 4>, <0 159 4>; interrupt-names = "rx", "tx"; clocks = <&bt_uart_clk>; };
'''

WIFI_DTS = '''    sdio1_clk: clock-sdio1 { compatible = "fixed-clock"; #clock-cells = <0>; clock-frequency = <50000000>; };
    mmc@2a200000 {
        compatible = "nikon,z50-wifi-sdio";
        reg = <0x2a200000 0x1000>;
        interrupts = <0 201 4>;
        clocks = <&sdio1_clk>, <&sdio1_clk>;
        clock-names = "core", "iface";
        bus-width = <4>;
        max-frequency = <50000000>;
        cap-sd-highspeed;
        fujitsu,cmd-dat-delay-select;
        sdhci-caps-mask = <0x7 0>; /* cap at SD high speed, 50 MHz */
        non-removable;
        no-sd;
        no-mmc;
        #address-cells = <1>;
        #size-cells = <0>;
        wifi@1 { compatible = "brcm,bcm4329-fmac"; reg = <1>; };
    };
'''


def stage_sources(src, work):
    """Copy the source tree to local scratch; go build must not touch the share."""
    ignore = shutil.ignore_patterns('__pycache__')
    shutil.copytree(src, work / 'srcwork', ignore=ignore)
    return work / 'srcwork'


def resolve_go(inputs, work):
    # Mirror the original builder: an env-provided Z50_GO wins; otherwise the
    # bundled SDK is used only when its std library is complete, else go.zip
    # is unpacked into the build workdir.
    sdk = inputs / 'buildenv/z50-go-sdk'
    env_go = os.environ.get('Z50_GO')
    if env_go is None and not (sdk / 'go/src/net/http/client.go').is_file():
        archive = sdk / 'go.zip'
        if hashlib.sha256(archive.read_bytes()).hexdigest() != 'b751a1136cb9d8a2e7ebb22c538c4f02c09b98138c7c8bfb78a54a4566c013b1':
            raise ValueError('expected the bundled Go 1.24.4 Windows SDK')
        with zipfile.ZipFile(archive) as z:
            z.extractall(work / 'gosdk')
        go = str(work / 'gosdk/go/bin/go.exe')
    else:
        go = env_go or str(sdk / 'go/bin/go.exe')
    return go


def default_kernel_dir(inputs, work, inputs_log):
    """Reconstruct a kernel build directory from the r102 release files."""
    release = R102 / 'release'
    kit = json.loads((R102 / 'manifest.json').read_text())
    rm = kit['release_manifest']
    kdir = work / 'kernel-r102'
    (kdir / 'arch/arm/boot').mkdir(parents=True)
    pairs = [
        (release / 'zImage', kdir / 'arch/arm/boot/zImage'),
        (R102 / 'ZIMAGE', kdir / 'arch/arm/boot/Image'),
        (release / 'System.map', kdir / 'System.map'),
        (release / 'kernel.config', kdir / '.config'),
    ]
    for source, dest in pairs:
        shutil.copy2(source, dest)
    checks = [
        (release / 'zImage', kdir / 'arch/arm/boot/zImage', rm['direct_kernel']['zImage_sha256'], 'r102 zImage'),
        (R102 / 'ZIMAGE', kdir / 'arch/arm/boot/Image', rm['direct_kernel']['Image_sha256'], 'r102 Image (card ZIMAGE)'),
        (release / 'System.map', kdir / 'System.map', rm['files']['System.map']['sha256'], 'r102 System.map'),
        (release / 'kernel.config', kdir / '.config', rm['files']['kernel.config']['sha256'], 'r102 kernel.config'),
    ]
    for source, path, expected, label in checks:
        got = file_meta(path)['sha256']
        if got != expected:
            raise ValueError(f'{label}: sha256 {got} does not match the r102 manifest {expected}')
        inputs_log.append({'name': label, 'path': str(source), **file_meta(source), 'verified': 'r102 manifest'})
    return kdir


def default_media_image(inputs, inputs_log):
    """Concatenate the five r102 media parts into one SquashFS image."""
    parts = sorted(R102.glob('M[0-9A-F][0-9A-F][0-9A-F][0-9A-F][0-9A-F][0-9A-F][0-9A-F].[0-9][0-9][0-9]'))
    if len(parts) != 5:
        raise ValueError(f'expected the five r102 media parts, found {parts}')
    digest = hashlib.sha256()
    total = 0
    with tempfile.NamedTemporaryFile(prefix='media93-', suffix='.sfs', delete=False) as out:
        for part in parts:
            with open(part, 'rb') as src:
                for chunk in iter(lambda: src.read(1 << 20), b''):
                    digest.update(chunk)
                    out.write(chunk)
            total += part.stat().st_size
        if digest.hexdigest()[:7].upper() != parts[0].stem[1:]:
            raise ValueError('media part names do not match the concatenated digest')
        for part in parts:
            inputs_log.append({'name': 'media part ' + part.name, 'path': str(part), **file_meta(part)})
        return Path(out.name), digest.hexdigest(), total


def build(output, src, inputs, kernel_dir=None, wifi_report=None, wifi_tools=None, desktop_image=None,
          bluetoothd=None, settings_image=None, media_image=None, youtube_library=None, full_ddr=False,
          media_single=False, sd_handover_ms=3000, kit_name=None):
    inputs_log = []
    # Defaults that other inputs validate against must be resolved first.
    media_temp = None
    if media_image is None and desktop_image is not None:
        media_temp, _digest, _total = default_media_image(inputs, inputs_log)
        media_image = media_temp
    work = Path(tempfile.mkdtemp(prefix='z50-linux2-'))
    if kernel_dir is None:
        kernel_dir = default_kernel_dir(inputs, work, inputs_log)
    if youtube_library and not media_image:
        raise ValueError('YouTube playback requires the VLC media layer')
    if media_image and (not desktop_image or settings_image):
        raise ValueError('the media layer includes settings and requires a base desktop')
    if settings_image and not desktop_image:
        raise ValueError('the settings layer requires the desktop image')
    if bluetoothd and not desktop_image:
        raise ValueError('Bluetooth desktop requires a desktop image')
    if desktop_image and not wifi_tools:
        raise ValueError('desktop requires the Wi-Fi userspace')
    if wifi_tools and not wifi_report:
        raise ValueError("Wi-Fi userspace requires the SDIO Wi-Fi kit")
    if wifi_report and not kernel_dir:
        raise ValueError("Wi-Fi requires an SDIO-enabled camera kernel")
    if kernel_dir and not full_ddr:
        raise ValueError("the Bluetooth kernel requires the camera DDR profile")
    if not 1000 <= sd_handover_ms <= 60000:
        raise ValueError('sd_handover_ms must stay inside the kernel patch range 1000..60000')
    if output.exists():
        raise ValueError('output must be a new directory')
    sys.path.insert(0, str(src / 'sapp'))
    sys.path.insert(0, str(src))
    # build_sapp_linux imports its assembler helpers from HERE.parents[1] /
    # mv10/apps/fwpatch; the pristine linux2 tree has none yet.
    fwpatch = src.parent / 'mv10' / 'apps' / 'fwpatch'
    if not fwpatch.is_dir():
        fwpatch = src.parent.parent / 'mv10' / 'apps' / 'fwpatch'
    if not fwpatch.is_dir():
        fwpatch = inputs / 'mv10' / 'apps' / 'fwpatch'
    sys.path.insert(0, str(fwpatch))
    inputs_log.append({'name': 'fwpatch assembler helpers', 'path': str(fwpatch), 'kind': 'directory'})
    from build_sapp_linux import write_kit
    from make_lcd_sequence import generate
    import make_lcd_sequence
    from pack import entry
    from extract_wifi import extract as extract_wifi

    go = resolve_go(inputs, work)
    dtc = os.environ.get('Z50_DTC', str(inputs / 'buildenv/temp-tools/z50-dtc-181/mingw64/bin/dtc.exe'))
    srcwork = stage_sources(src, work)
    inputs_log.append({'name': 'source tree', 'path': str(src), 'kind': 'directory'})
    # The replay sequence derives from USB traces that only exist under the
    # inputs root; generate the same bytes the r102 build generated.
    make_lcd_sequence.RUN = inputs / 'usbtrace/runs/lcd-probe-20261123'
    (srcwork / 'lcd_sequence.txt').write_text(generate(), encoding='ascii')
    inputs_log.append({'name': 'usbtrace lcd-probe replay logs', 'path': str(make_lcd_sequence.RUN), 'kind': 'directory'})

    try:
        if kernel_dir != work / 'kernel-r102':
            inputs_log.append({'name': 'kernel build directory', 'path': str(kernel_dir), 'kind': 'directory'})
        tmp = work / 'tmp'
        tmp.mkdir()
        env = dict(os.environ, GOOS='linux', GOARCH='arm', GOARM='7,softfloat', CGO_ENABLED='0')
        subprocess.run([go, 'build', '-trimpath', '-ldflags=-s -w', '-o', str(tmp / 'init'), '.'],
                       cwd=srcwork, env=env, check=True)
        app = (tmp / 'init').read_bytes()
        assert app[:6] == b'\x7fELF\x01\x01' and struct.unpack_from('<H', app, 18)[0] == 40
        inputs_log.append({'name': 'Go init binary (built from source tree)', 'path': str(srcwork), **meta(app)})
        archive = b''.join(entry(d, 0o40755, ino=i) for i, d in enumerate(('dev', 'proc', 'sys', 'run', 'lib', 'lib/firmware', 'lib/firmware/brcm'), 1))
        archive += entry('dev/console', 0o20600, ino=20, major=5, minor=1)
        archive += entry('init', 0o100755, app, 21)
        patch = srcwork / 'firmware/brcm/BCM4345C0.hcd'
        subprocess.run([sys.executable, '-I', str(srcwork / 'extract_bt_patch.py'),
                        str(inputs / 'buildenv/work/eg.bin'), str(patch), '--check'],
                       check=True, stdout=subprocess.DEVNULL)
        inputs_log.append({'name': 'stock firmware dump eg.bin', 'path': str(inputs / 'buildenv/work/eg.bin'), **file_meta(inputs / 'buildenv/work/eg.bin')})
        inputs_log.append({'name': 'BCM4345C0.hcd (from source tree)', 'path': str(patch), **file_meta(patch)})
        archive += entry('lib/firmware/brcm/BCM4345C0.hcd', 0o100644, patch.read_bytes(), 22)
        next_ino = 23
        if wifi_report:
            blobs = extract_wifi((inputs / 'buildenv/work/eg.bin').read_bytes(), wifi_report.read_bytes())
            inputs_log.append({'name': 'WLANID.BIN Wi-Fi report', 'path': str(wifi_report), **file_meta(wifi_report)})
            for name in ('brcmfmac43455-sdio.bin', 'brcmfmac43455-sdio.nikon,z50.txt'):
                archive += entry('lib/firmware/brcm/' + name, 0o100644, blobs[name], next_ino)
                next_ino += 1
        if wifi_tools:
            import tarfile
            inputs_log.append({'name': 'r89 soft-float Wi-Fi tools tar', 'path': str(wifi_tools), **file_meta(wifi_tools)})
            files = {}
            with tarfile.open(wifi_tools, 'r:') as tar:
                for item in tar:
                    name = item.name.removeprefix('./')
                    if not item.isfile() or not re.fullmatch(r'(bin|sbin|usr/sbin|usr/lib|lib|lib/firmware)/[\w.+-]+', name) or name in files:
                        raise ValueError(f'unexpected Wi-Fi archive member: {item.name}')
                    data = tar.extractfile(item).read()
                    if not name.startswith('lib/firmware/'):
                        if (len(data) < 52 or data[:6] != b'\x7fELF\x01\x01' or
                                struct.unpack_from('<H', data, 18)[0] != 40 or
                                struct.unpack_from('<I', data, 36)[0] & 0x400):
                            raise ValueError(f'expected soft-float ARM ELF: {name}')
                    files[name] = (0o100755, data)
            required = {'bin/busybox', 'sbin/wpa_supplicant', 'sbin/wpa_cli', 'usr/sbin/iw', 'lib/ld-linux.so.3', 'lib/firmware/regulatory.db', 'lib/firmware/regulatory.db.p7s'}
            if not required.issubset(files):
                raise ValueError('incomplete Wi-Fi userspace')
            files['etc/wifi-dhcp.sh'] = (0o100755, (srcwork / 'wifi-dhcp.sh').read_bytes().replace(b'\r\n', b'\n'))
            for dirname in ('bin', 'etc', 'sbin', 'usr', 'usr/lib', 'usr/sbin'):
                archive += entry(dirname, 0o40755, ino=next_ino)
                next_ino += 1
            for name, (mode, content) in sorted(files.items()):
                archive += entry(name, mode, content, ino=next_ino)
                next_ino += 1
        if desktop_image:
            with desktop_image.open('rb') as image_file:
                if image_file.read(4) != b'hsqs':
                    raise ValueError('desktop image must be SquashFS')
                image_file.seek(0)
                desktop_digest = hashlib.file_digest(image_file, 'sha256').hexdigest()
            inputs_log.append({'name': 'DESK93.SFS base desktop image', 'path': str(desktop_image), **file_meta(desktop_image)})
            archive += entry('etc/z50-desktop', 0o40755, ino=next_ino)
            next_ino += 1
            photo = (srcwork / 'desktop/wallpaper.jpg').read_bytes()
            archive += entry('etc/z50-desktop/wallpaper.jpg', 0o100644, photo, next_ino)
            next_ino += 1
            with desktop_image.open('rb') as base:
                blocks = b''.join(hashlib.sha256(chunk).digest()
                                  for chunk in iter(lambda: base.read(1 << 20), b''))
            archive += entry('etc/z50-desktop/image.blocks', 0o100644, blocks, next_ino)
            next_ino += 1
            if settings_image:
                layer = settings_image.read_bytes()
                if layer[:4] != b'hsqs':
                    raise ValueError('the settings layer must be SquashFS')
                inputs_log.append({'name': 'settings layer apps.sfs', 'path': str(settings_image), **file_meta(settings_image)})
                archive += entry('etc/z50-desktop/apps.sfs', 0o100644, layer, next_ino)
                next_ino += 1
            if media_image:
                with media_image.open('rb') as media:
                    if media.read(4) != b'hsqs':
                        raise ValueError('the media layer must be SquashFS')
                    media.seek(0)
                    media_digest = hashlib.file_digest(media, 'sha256').hexdigest()
                with media_image.open('rb') as media:
                    blocks = b''.join(hashlib.sha256(chunk).digest()
                                      for chunk in iter(lambda: media.read(1 << 20), b''))
                archive += entry('etc/z50-desktop/media.blocks', 0o100644, blocks, next_ino)
                next_ino += 1
                for name, value in [('media.sha256', media_digest), ('media.bytes', str(media_image.stat().st_size))]:
                    archive += entry('etc/z50-desktop/' + name, 0o100644, value.encode(), next_ino)
                    next_ino += 1
            if bluetoothd:
                daemon = bluetoothd.read_bytes()
                if hashlib.sha256(daemon).hexdigest() != 'd6c4e360f7b095d5eb1dc4737a3a80ea2221b477cda732533dc9e0a5ecd99aa7':
                    raise ValueError('unexpected armel bluetoothd')
                inputs_log.append({'name': 'Debian bookworm armel bluetoothd', 'path': str(bluetoothd), **file_meta(bluetoothd)})
                helpers = ['bt-bus.conf', 'bluetooth.py']
                for name, data in [('bluetoothd', daemon)] + [(n, (srcwork / 'desktop' / n).read_bytes().replace(b'\r\n', b'\n')) for n in helpers]:
                    archive += entry('etc/z50-desktop/' + name, 0o100644, data, next_ino)
                    next_ino += 1
            if youtube_library:
                inputs_log.append({'name': 'YT101.ZIP CPython archive', 'path': str(youtube_library), **file_meta(youtube_library)})
                archive += entry('etc/z50-desktop/yt.sha256', 0o100644, hashlib.sha256(youtube_library.read_bytes()).hexdigest().encode(), next_ino)
                next_ino += 1
            helpers = ['browser.py', 'youtube.py', 'lcd_video.py', 'focus.py', 'input.py', 'prewarm.py', 'jwmrc', 'mount.sh', 'session.sh', 'bluetooth-store.sh', 'launch.sh', 'image.bytes', 'image.sha256']
            if (srcwork / 'desktop/startup-pages.json').is_file():
                helpers.append('startup-pages.json')
            for name in helpers:
                if name == 'image.sha256':
                    data = desktop_digest.encode()
                elif name == 'image.bytes':
                    data = str(desktop_image.stat().st_size).encode()
                else:
                    data = (srcwork / 'desktop' / name).read_bytes().replace(b'\r\n', b'\n')
                archive += entry('etc/z50-desktop/' + name, 0o100644, data, next_ino)
                next_ino += 1
        archive += entry('TRAILER!!!', 0, ino=next_ino)
        initrd = gzip.compress(archive, mtime=0)

        bundle = tmp / 'bundle'
        shutil.copytree(inputs / 'out/release-sapp2-r48', bundle)
        inputs_log.append({'name': 'release-sapp2-r48 loader bundle', 'path': str(inputs / 'out/release-sapp2-r48'), 'kind': 'directory'})
        dts = (bundle / 'board.dts').read_text()
        dts = re.sub(r'linux,initrd-end=<0x[0-9a-f]+>', f'linux,initrd-end=<0x{0xa8100000 + len(initrd):x}>', dts)
        dts = dts.replace('z50_stages.rampd=0', 'z50_stages.rampd=0 z50_stages.lcd_mode=0 z50.logdev=/dev/mmcblk0p1')
        early_sd = bool(kernel_dir and re.search(r' [a-zA-Z] sd_handover_ms$', (kernel_dir / 'System.map').read_text(), re.M))
        if early_sd:
            dts = dts.replace('loglevel=7', 'loglevel=3').replace(
                'z50_stages.pgdump=1', f'z50_stages.pgdump=0 z50_stages.sd_handover_ms={sd_handover_ms}')
            if f'z50_stages.sd_handover_ms={sd_handover_ms}' not in dts:
                raise ValueError('early SD handover was not configured')
        dts, n = re.subn(r'framebuffer@dfc00000\s*\{[^}]+\};', '', dts)
        assert n == 1 and 'region@dfc00000' in dts
        if full_ddr:
            dts, count = re.subn(r'memory@a0000000\s*\{\s*device_type\s*=\s*"memory";\s*reg\s*=\s*<0xa0000000 0x40000000>;',
                                 'memory@80000000 { device_type = "memory"; reg = <0x80000000 0x80000000>;', dts)
            assert count == 1
            assert dts.count('    timer {') == 1
            dts = dts.replace('    timer {', BT_UART_DTS + (WIFI_DTS if wifi_report else '') + '    timer {')
            dts = dts.replace('region@dfc00000 {', 'region@a0000000 { reg = <0xa0000000 0x4000>; }; radio@c1000000 { reg = <0xc1000000 0x60a000>; no-map; }; bt-config@c509d000 { reg = <0xc509d000 0x1000>; no-map; }; region@dfc00000 {')
        (bundle / 'board.dts').write_text(dts, encoding='ascii')
        subprocess.run([dtc, '-I', 'dts', '-O', 'dtb', '-o', str(bundle / 'board.dtb'), str(bundle / 'board.dts')], check=True)
        (bundle / 'initramfs.cpio.gz').write_bytes(initrd)
        manifest = json.loads((bundle / 'manifest.json').read_text())
        if kernel_dir:
            for dest, source in (('zImage', 'arch/arm/boot/zImage'), ('System.map', 'System.map'), ('kernel.config', '.config')):
                shutil.copy2(kernel_dir / source, bundle / dest)
            config = set((bundle / 'kernel.config').read_text().splitlines())
            if wifi_report:
                required = {line for line in (srcwork / 'kernel/z50-wifi.config').read_text().splitlines() if line.endswith('=y')}
                missing = (required | {'CONFIG_MMC_SDHCI_MILBEAUT=y'}) - config
                if missing:
                    raise ValueError(f'missing Wi-Fi kernel options: {sorted(missing)}')
            for option in ('NET', 'BT', 'BT_LE', 'BT_BREDR', 'BT_HCIUART', 'BT_HCIUART_H4', 'SERIAL_MILBEAUT_USIO', 'COMMON_CLK', 'USB_G_SERIAL', 'HIGHMEM', 'SMP'):
                if f'CONFIG_{option}=y' not in config:
                    raise ValueError(f'missing built-in {option}')
            original = set((inputs / 'out/release-sapp2-r48/kernel.config').read_text().splitlines())
            missing = {option for option in original if option.endswith('=y')} - config
            if missing:
                raise ValueError(f'lost camera kernel options: {sorted(missing)}')
            raw_kernel = (kernel_dir / 'arch/arm/boot/Image').read_bytes()
            kernel_hash = meta((bundle / 'zImage').read_bytes())['sha256']
            raw_hash = meta(raw_kernel)['sha256']
            manifest['direct_kernel'] = {'zImage_sha256': kernel_hash, 'Image_sha256': raw_hash}
            symbols = {}
            for line in (bundle / 'System.map').read_text().splitlines():
                address, _, name = line.split()[:3]
                if name in ('_text', '_end'):
                    symbols[name] = int(address, 16)
            footprint = symbols['_end'] - symbols['_text']
            for region in manifest['regions_end_exclusive']:
                if region[0] == 'kernel':
                    region[2] = region[1] + footprint
                elif region[0] == 'zImage':
                    region[2] = region[1] + (bundle / 'zImage').stat().st_size
            manifest['files']['System.map'] = meta((bundle / 'System.map').read_bytes())
        for name in manifest['files']:
            manifest['files'][name] = meta((bundle / name).read_bytes())
        for region in manifest['regions_end_exclusive']:
            if region[0] == 'initramfs':
                region[2] = region[1] + len(initrd)
            if region[0] == 'dtb':
                region[2] = region[1] + (bundle / 'board.dtb').stat().st_size
        if full_ddr:
            for region in manifest['regions_end_exclusive']:
                if region[0] in ('kernel', 'zImage'):
                    region[1] -= 0x20000000
                    region[2] -= 0x20000000
            manifest['regions_end_exclusive'].append(['boot-service', 0xa0000000, 0xa0004000])
            manifest['regions_end_exclusive'].append(['bt-config', 0xc509d000, 0xc509e000])
            manifest['regions_end_exclusive'].append(['radio', 0xc1000000, 0xc160a000])
            manifest['ddr'] = 'Load files in the original window, switch DDR from boot SRAM with IRQs masked, verify 32 sample addresses, locate and CRC-check staged regions before kernel entry.'
        regions = sorted(manifest['regions_end_exclusive'], key=lambda r: r[1])
        for left, right in zip(regions, regions[1:]):
            assert left[2] <= right[1], (left, right)
        manifest['hardware_validation'] = 'pending'
        if full_ddr:
            manifest['card_kernel_format'] = 'Image'
            manifest['upper_bank_boot'] = 'On verified Image at 0xc0008000, enter it in place with DTB at 0xc8000000, initrd at 0xc8100000, and RAM limited to the upper 1 GiB.'
        if kernel_dir:
            manifest['r84'] = ('R48 camera patches; Linux Bluetooth core with the H4 line discipline and the Milbeaut USIO driver; userspace drives the BCM43455 over UART_2 from the A7 with ARM926 held: MCU power, Broadcom patchram from the stock image, hci0. '
                               'R79: the stock handshake with the power controller (listener request before prepare, replies to its status frames), prepare-off after power-off, GPIO data writes carry the pin mask, TCFLSH ioctl value, P8.13 released while on, bt pins / bt mcu / mcu console reports. '
                               'R80: bt open works (TCFLSH result), bt frame FAMILY ROUTE HEX sends any transport frame, console frames of any family are logged for a moment. R81: console baud rates in bits per second, configured as raw 8N1 on the radio UART. R82: confirmed 115200 baud with RTS/CTS for all patch records and post-launch requests; corrected Linux H4 attach and handling of interrupted reads. R83: select a discovered Classic gamepad, pair through Linux management and route HID input to the cursor. R84: cached native YYUV menu, partial cursor updates and elapsed-time pointer movement.')
        if wifi_report:
            manifest['r85'] = 'BCM43455 SDIO bring-up. Probe explicitly from USB after the R84 radio power sequence.'
            manifest['r86'] = 'Enable the SDIO1 CMD/DAT delay measured in stock WT03. Wi-Fi enumeration pending hardware test.'
            manifest['r87'] = 'Fixed 1.8 V SDIO1 signaling from initial power-up. CMD5 returned three functions on hardware; kernel enumeration pending.'
        if wifi_tools:
            manifest['armel_wifi_tools_sha256'] = hashlib.sha256(wifi_tools.read_bytes()).hexdigest()
            manifest['r90'] = 'Enable ARM kuser helpers for the soft-float Wi-Fi clients.'
            manifest['r91'] = 'Use the private runtime directory for wpa_cli sockets and add wifi test for DNS and HTTP.'
            manifest['r92'] = 'Use the Go HTTP client for the connectivity check on Cortex-A7.'
        if desktop_image:
            for key in ('SQUASHFS', 'BLK_DEV_LOOP', 'OVERLAY_FS', 'USER_NS', 'PID_NS', 'SECCOMP_FILTER'):
                if 'CONFIG_' + key + '=y' not in config:
                    raise ValueError('desktop requires CONFIG_' + key)
            if bluetoothd:
                for key in ('HID_GENERIC', 'UHID', 'BT_HIDP', 'INPUT_EVDEV'):
                    if 'CONFIG_' + key + '=y' not in config:
                        raise ValueError('Bluetooth desktop requires CONFIG_' + key)
        manifest['r102-preserved'] = ('Built from the linux2 source tree with the unchanged r102 kernel, '
                                      f'sd_handover_ms={sd_handover_ms}, media layer '
                                      + ('as one MEDIA93.SFS card file' if media_single else 'as five M-parts'))
        manifest['inputs'] = inputs_log
        (bundle / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        if kit_name is None:
            kit_name = 'linux-r102-early-desktop' if (kernel_dir and early_sd and media_image) else \
                       'linux-r102-desktop' if media_image else \
                       'linux-r93-desktop-webkit' if desktop_image else \
                       'linux-r92-wifi-http' if wifi_tools else \
                       'linux-r87-wifi-1v8' if wifi_report else 'linux-r84-cursor' if kernel_dir else 'linux-r49'
        write_kit(bundle, output, powerup='stocknopd', kit=kit_name, full_ddr=full_ddr,
                  raw_digest=raw_hash if kernel_dir else None)
        if desktop_image:
            shutil.copyfile(desktop_image, output / 'DESK93.SFS')
            kit_manifest = output / 'manifest.json'
            kit = json.loads(kit_manifest.read_text())
            kit['kit'] = kit_name
            kit['card_root']['DESK93.SFS'] = {'bytes': desktop_image.stat().st_size, 'sha256': desktop_digest}
            if youtube_library:
                shutil.copyfile(youtube_library, output / 'YT101.ZIP')
                kit['card_root']['YT101.ZIP'] = meta(youtube_library.read_bytes())
            if media_image:
                if media_single:
                    media_bytes = media_image.read_bytes()
                    (output / 'MEDIA93.SFS').write_bytes(media_bytes)
                    kit['card_root']['MEDIA93.SFS'] = {
                        'bytes': len(media_bytes), 'sha256': media_digest,
                        'note': 'single-file media layer; the r102 init expects five M-parts, modified init (r104+) is required to use this',
                    }
                else:
                    with media_image.open('rb') as media:
                        index = 0
                        while part := media.read(16 << 20):
                            name = f'M{media_digest[:7].upper()}.{index:03d}'
                            (output / name).write_bytes(part)
                            kit['card_root'][name] = meta(part)
                            index += 1
            kit['inputs'] = inputs_log
            kit['sd_handover_ms'] = sd_handover_ms if early_sd else None
            kit_manifest.write_text(json.dumps(kit, indent=2) + '\n')
            shutil.copytree(srcwork / 'desktop', output / 'src-desktop', ignore=shutil.ignore_patterns('__pycache__'))
        installer = (inputs / 'out/linux-r48/prepare-card.ps1').read_text(encoding='utf-8-sig')
        (output / 'prepare-card.ps1').write_text(installer.replace('linux-r48', kit_name), encoding='utf-8-sig')
        shutil.copytree(bundle, output / 'release')
        src_copy = output / 'src'
        src_copy.mkdir()
        for pattern in ('*.go', '*.bin', 'go.mod', 'lcd_sequence.txt', 'make_lcd_sequence.py', 'build_lcd_release.py'):
            for p in srcwork.glob(pattern):
                shutil.copy2(p, src_copy / p.name)
        if wifi_report:
            shutil.copy2(srcwork / 'extract_wifi.py', src_copy)
            for name in ('z50-wifi-sdhci.patch', 'z50-wifi.config'):
                shutil.copy2(srcwork / 'kernel' / name, output / 'release' / name)
        if early_sd:
            shutil.copy2(srcwork / 'kernel/z50-sd-handover-time.patch', output / 'release')
        if wifi_tools:
            for name in ('wifi-dhcp.sh', 'build_wifi_armel.py', 'wifi_connect.py', 'bt_console.py',
                         'smoke_wifi.py', 'pack.py'):
                shutil.copy2(srcwork / name, src_copy / name)
        print('Built', output)
        print('INITRD.GZ', meta(initrd))
    finally:
        if media_temp is not None:
            try:
                os.remove(media_temp)
            except OSError:
                pass
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--src', type=Path, default=DEFAULT_SRC, help='source tree to build (never modified)')
    parser.add_argument('--inputs-root', type=Path, default=DEFAULT_INPUTS, help='tree holding buildenv/ and out/ inputs')
    parser.add_argument('--ddr2g', action='store_true', help='build the camera 2 GiB DDR profile (r102 uses it)')
    parser.add_argument('--kernel-dir', type=Path, help='kernel build dir with arch/arm/boot/zImage, Image, System.map, .config (default: reconstructed r102)')
    parser.add_argument('--wifi-report', type=Path, help='WLANID.BIN capture (default: the r102 camera capture under the inputs root)')
    parser.add_argument('--wifi-tools', type=Path, help='soft-float runtime tar (default: inputs buildenv/r89-wifi-tools.tar)')
    parser.add_argument('--desktop-image', type=Path, help='SquashFS base desktop (default: r102 DESK93.SFS)')
    parser.add_argument('--settings-image', type=Path, help='optional settings layer (r102 had none)')
    parser.add_argument('--media-image', type=Path, help='SquashFS media layer (default: r102 five parts concatenated)')
    parser.add_argument('--youtube-library', type=Path, help='CPython archive (default: r102 YT101.ZIP)')
    parser.add_argument('--bluetoothd', type=Path, required=True, help='Debian bookworm armel bluetoothd (sha256 d6c4e360...)')
    parser.add_argument('--media-single', action='store_true', help='place the media layer on the card as one MEDIA93.SFS file instead of five parts')
    parser.add_argument('--sd-handover-ms', type=int, default=3000, help='z50_stages.sd_handover_ms bootargs value (r102: 3000)')
    parser.add_argument('--kit-name', help='kit name for manifest.json (default: linux-r102-early-desktop lineage)')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.wifi_report is None:
        args.wifi_report = DEFAULT_INPUTS / 'out/camera-runs/stock-touch-radio-20261128-132307/WLANID.BIN'
    if args.wifi_tools is None:
        args.wifi_tools = DEFAULT_INPUTS / 'buildenv/r89-wifi-tools.tar'
    if args.desktop_image is None:
        args.desktop_image = R102 / 'DESK93.SFS'
    if args.youtube_library is None:
        args.youtube_library = R102 / 'YT101.ZIP'
    build(args.output.resolve(), args.src.resolve(), args.inputs_root.resolve(), args.kernel_dir,
          args.wifi_report, args.wifi_tools, args.desktop_image, args.bluetoothd, args.settings_image,
          args.media_image, args.youtube_library, args.ddr2g, args.media_single, args.sd_handover_ms,
          args.kit_name)
