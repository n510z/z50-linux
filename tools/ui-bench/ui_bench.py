"""Boot the Z50 desktop kit in QEMU once and collect one Z50-UI-BENCH result.

Run it under the QEMU slot wrapper:
  python -I -X utf8 -u C:\\tmp\\z50-linux2-coord\\qemu_slot.py run --owner L-T --wait-min 180 -- \\
    python -I -X utf8 -u ui_bench.py --label baseline-r102 --out RUNDIR \\
      --kernel ZIMAGE --initrd INITRD.GZ --squashfs DESK93.SFS

Without --card the SquashFS is attached read-only on virtio-blk and the
cmdline gets z50.desktop_test=1 (the Go init takes /dev/vda). With --card
an exFAT card image boots the packaged /init. The stand rewrites a local
copy of INITRD.GZ: the kit cpio (minus the media layer metadata, which
needs SD card parts QEMU does not have) plus a second cpio with the bench
files. --with-media-parts keeps the media metadata and injects the M-parts
under /run/z50-log instead (the initramfs grows by the full media image).
"""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

TESTS = Path(__file__).resolve().parent
DEFAULT_QEMU = Path(r'Z:\proshivka\линукс\buildenv\z50-go-sdk\qemu\qemu-system-arm.exe')
DEFAULT_DESKTOP_DIR = TESTS.parent / 'base' / 'desktop'
DEFAULT_SRC_ROOT = TESTS.parent / 'base'
MEDIA_META = ('etc/z50-desktop/media.sha256', 'etc/z50-desktop/media.bytes', 'etc/z50-desktop/media.blocks')


def gunzip_members(raw):
    data = bytearray()
    pos = 0
    while pos + 2 <= len(raw):
        if raw[pos:pos + 2] != b'\x1f\x8b':
            break
        d = zlib.decompressobj(16 + zlib.MAX_WBITS)
        data += d.decompress(raw[pos:])
        pos += len(raw[pos:]) - len(d.unused_data)
    return bytes(data)


def parse_cpio(blob):
    entries = []
    off = 0
    while off + 110 <= len(blob) and blob[off:off + 6] in (b'070701', b'070702'):
        fields = [int(blob[off + 6 + i * 8:off + 14 + i * 8], 16) for i in range(13)]
        ino, mode, uid, gid, nlink, mtime, size, devmaj, devmin, rmaj, rmin, namesize, check = fields
        name = blob[off + 110:off + 110 + namesize - 1].decode('utf-8', 'replace')
        dstart = (off + 110 + namesize + 3) & ~3
        entries.append(dict(ino=ino, mode=mode, uid=uid, gid=gid, nlink=nlink, mtime=mtime,
                            devmaj=devmaj, devmin=devmin, rmaj=rmaj, rmin=rmin, name=name,
                            data=blob[dstart:dstart + size]))
        off = (dstart + size + 3) & ~3
    return entries


def serialize_cpio(entries):
    out = bytearray()
    for e in entries:
        name = e['name'].encode() + b'\0'
        fields = (e['ino'], e['mode'], e['uid'], e['gid'], e['nlink'], e['mtime'],
                  len(e['data']), e['devmaj'], e['devmin'], e['rmaj'], e['rmin'], len(name), 0)
        head = b'070701' + b''.join(f'{n:08x}'.encode() for n in fields) + name
        out += head + bytes(-len(head) % 4) + e['data'] + bytes(-len(e['data']) % 4)
    return bytes(out)


def entry(name, mode, data, ino, major=0, minor=0):
    return dict(ino=ino, mode=mode, uid=0, gid=0, nlink=1, mtime=0, devmaj=0, devmin=0,
                rmaj=major, rmin=minor, name=name, data=data)


class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        source = self.server.fixtures.get(self.path)
        if not source:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', 'video/mp4')
        self.send_header('Content-Length', str(source.stat().st_size))
        self.end_headers()
        with source.open('rb') as stream:
            shutil.copyfileobj(stream, self.wfile)

    def do_POST(self):
        if not self.path.startswith('/upload'):
            self.send_error(404)
            return
        name = re.sub(r'[^A-Za-z0-9._-]', '_', self.path.split('name=')[-1])
        data = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        (self.server.outdir / name).write_bytes(data)
        self.send_response(200)
        self.send_header('Content-Length', '2')
        self.end_headers()
        self.wfile.write(b'ok')

    def log_message(self, *_):
        pass


def prepare_initrd(opt, outdir, port, budget, fixtures):
    """Build the test initramfs from the kit INITRD.GZ.

    Default: the kit cpio is re-serialized without the media layer metadata
    (media.sha256/bytes/blocks need SD parts QEMU does not provide).
    --with-media-parts: the kit cpio is kept byte-identical and only a second
    cpio is appended (the proven pattern), carrying the bench files plus the
    M-parts under /run/z50-log so the media assembly runs as on camera.
    """
    kit_raw = opt.initrd.read_bytes()
    base_entries = parse_cpio(gunzip_members(kit_raw))
    init_binary = None
    for e in reversed(base_entries):
        if e['name'] == 'init' and e['mode'] == 0o100755:
            init_binary = e['data']
            break
    if opt.with_media_parts:
        first_member = kit_raw
        stripped = False
    else:
        kept = [e for e in base_entries if e['name'] not in MEDIA_META]
        stripped = len(kept) != len(base_entries)
        first_member = gzip.compress(serialize_cpio(kept) + serialize_cpio([entry('TRAILER!!!', 0, b'', 1)]), mtime=0)

    lf = lambda name: (opt.desktop_dir / name).read_bytes().replace(b'\r\n', b'\n')
    guest_text = (TESTS / 'guest' / 'ui_bench_guest.py').read_text(encoding='utf-8')
    guest_text = guest_text.replace('BENCHPORT', str(port)).replace('BUDGET = 850', 'BUDGET = %d' % budget)
    appended = []
    ino = 300
    if not opt.card:
        appended.append(entry('etc/z50-desktop', 0o40755, b'', ino))
        ino += 1
        # /desktop-init lives at the initramfs root, like the original stand.
        appended.append(entry('desktop-init', 0o100755, init_binary or b'', ino))
        ino += 1
        appended.append(entry('etc/z50-desktop/wallpaper.jpg', 0o100644,
                              (opt.desktop_dir / 'wallpaper.jpg').read_bytes(), ino))
        ino += 1
        with opt.squashfs.open('rb') as f:
            appended.append(entry('etc/z50-desktop/image.sha256', 0o100644,
                                  hashlib.file_digest(f, 'sha256').hexdigest().encode(), ino))
        ino += 1
        for name in ('browser.py', 'focus.py', 'input.py', 'mount.sh', 'jwmrc', 'launch.sh', 'prewarm.py'):
            if not (opt.desktop_dir / name).is_file():
                continue  # the r102 base tree has no prewarm.py; keep the baseline intact
            appended.append(entry('etc/z50-desktop/' + name, 0o100644, lf(name), ino))
            ino += 1
    for name in ('video_timing.py',):
        appended.append(entry('etc/z50-desktop/' + name, 0o100644, lf(name), ino))
        ino += 1
    appended.append(entry('etc/z50-desktop/smoke.py', 0o100644, guest_text.encode(), ino))
    ino += 1
    session = lf('session.sh').replace(b'wait "$wm"', b'python3 /opt/z50/smoke.py &\nwait "$wm"')
    appended.append(entry('etc/z50-desktop/session.sh', 0o100644, session, ino))
    ino += 1
    injected = 0
    # In card mode the media layer must come from the card itself: keep the
    # metadata in the kit cpio but do not inject the image into the initramfs
    # (the card mount over /run/z50-log would shadow it anyway).
    if opt.with_media_parts and not opt.card:
        parts_dir = opt.media_parts_dir or opt.initrd.parent
        parts = sorted(parts_dir.glob('M[0-9A-F]*.[0-9][0-9][0-9]'))
        single = parts_dir / 'MEDIA93.SFS'
        if not parts and not single.is_file():
            raise ValueError('--with-media-parts: no M*.??? parts or MEDIA93.SFS next to the initrd')
        appended.append(entry('run/z50-log', 0o40755, b'', ino))
        ino += 1
        for part in parts:
            appended.append(entry('run/z50-log/' + part.name, 0o100644, part.read_bytes(), ino))
            ino += 1
        injected = len(parts)
        if single.is_file():
            # The r103 init mounts this file directly, no assembly needed.
            appended.append(entry('run/z50-log/MEDIA93.SFS', 0o100644, single.read_bytes(), ino))
            ino += 1
            injected += 1

    # web-probe: minimal root setup, fixture provisioning for card mode.
    probe = ['#!/bin/busybox sh', 'set -eu', 'B=/bin/busybox',
             '$B mount -t devtmpfs devtmpfs /dev', '$B mount -t proc proc /proc', '$B mount -t sysfs sysfs /sys',
             '$B date -s @%d' % int(time.time()), '$B ip link set lo up', '$B ip link set eth0 up',
             '$B ip addr add 10.0.2.15/24 dev eth0', '$B ip route add default via 10.0.2.2',
             'echo nameserver 10.0.2.3 >/etc/resolv.conf',
             'echo WEB-PROBE-USERSPACE-START']
    if opt.card and fixtures:
        probe += ['$B mkdir -p /testcard', '$B mount -t exfat /dev/vda1 /testcard', '$B mkdir -p /testcard/DCIM']
        for i, name in enumerate(sorted(fixtures)):
            probe += [f'$B cp /test-asset-{i} /testcard{name}', f'$B rm /test-asset-{i}']
        probe.append('$B umount /testcard')
    probe.append('exec ' + ('/init' if opt.card else '/desktop-init'))
    appended.append(entry('web-probe', 0o100755, '\n'.join(probe).encode(), ino))
    ino += 1
    for i, name in enumerate(sorted(fixtures)):
        appended.append(entry(f'test-asset-{i}', 0o100644, fixtures[name].read_bytes(), ino))
        ino += 1
    trailer = entry('TRAILER!!!', 0, b'', ino)
    test_initrd = outdir / 'initrd.gz'
    test_initrd.write_bytes(first_member
                            + gzip.compress(serialize_cpio(appended) + serialize_cpio([trailer]),
                                            compresslevel=1, mtime=0))
    return test_initrd, init_binary is not None, stripped, injected


def parse_go_duration(text):
    # Go time.Duration.String(): e.g. 2.698608ms, 1.5s, 1m5.2s, 4m0.01s.
    total = 0.0
    for value, unit in re.findall(r'([0-9.]+)(ns|us|ms|s|m|h)', text):
        factor = {'ns': 1e-9, 'us': 1e-6, 'ms': 1e-3, 's': 1.0, 'm': 60.0, 'h': 3600.0}[unit]
        total += float(value) * factor
    return round(total, 3)


def stat_hash(path):
    if path is None or not path.is_file():
        return {'bytes': None, 'sha256': None}
    with path.open('rb') as f:
        return {'bytes': os.fstat(f.fileno()).st_size, 'sha256': hashlib.file_digest(f, 'sha256').hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--qemu', type=Path, default=DEFAULT_QEMU)
    parser.add_argument('--kernel', type=Path, required=True, help='camera zImage')
    parser.add_argument('--initrd', type=Path, required=True, help='kit INITRD.GZ (read-only; a test copy is built)')
    parser.add_argument('--squashfs', type=Path, help='DESK93.SFS (required without --card)')
    parser.add_argument('--card', type=Path, help='exFAT card image for packaged /init boot')
    parser.add_argument('--video', type=Path, help='H.264 MP4 fixture for the player probe')
    parser.add_argument('--desktop-dir', type=Path, default=DEFAULT_DESKTOP_DIR)
    parser.add_argument('--media-parts-dir', type=Path, help='directory with M*.??? parts for --with-media-parts')
    parser.add_argument('--with-media-parts', action='store_true')
    parser.add_argument('--timeout-s', type=int, default=900)
    opt = parser.parse_args()
    if not opt.card and not opt.squashfs:
        parser.error('--squashfs is required without --card')
    outdir = opt.out
    outdir.mkdir(parents=True, exist_ok=True)
    if (outdir / 'result.json').exists():
        raise SystemExit('result.json already exists in ' + str(outdir))
    for name in ('session.sh', 'launch.sh', 'video_timing.py', 'wallpaper.jpg'):
        if not (opt.desktop_dir / name).is_file():
            raise SystemExit(f'missing desktop file: {opt.desktop_dir / name}')
    if not (TESTS / 'guest' / 'ui_bench_guest.py').is_file():
        raise SystemExit('missing guest script tests/guest/ui_bench_guest.py')

    server = ThreadingHTTPServer(('127.0.0.1', 0), Fixture)
    server.outdir = outdir
    server.fixtures = {'/sample.mp4': opt.video} if opt.video else {}
    Thread(target=server.serve_forever, daemon=True).start()

    test_initrd, have_init, media_stripped, media_injected = prepare_initrd(
        opt, outdir, server.server_port, max(120, opt.timeout_s - 60), server.fixtures)
    if not opt.card and not have_init:
        raise SystemExit('no init binary found inside the source initramfs')

    append = 'z50.logdev=/dev/vda1' if opt.card else 'z50.desktop_test=1'
    qemu_args = [str(opt.qemu.resolve()), '-M', 'virt,highmem=off', '-cpu', 'cortex-a7,neon=off,vfp-d32=off,vfp=off',
                 '-m', '1450', '-smp', '2', '-kernel', str(opt.kernel.resolve()), '-initrd', str(test_initrd.resolve()),
                 '-append', f'console=ttyAMA0 rdinit=/web-probe panic=3 {append}',
                 '-netdev', 'user,id=net', '-device', 'virtio-net-device,netdev=net',
                 '-drive', 'if=none,id=disk,format=raw,' + ('snapshot=on,file=' + str(opt.card.resolve()) if opt.card else 'readonly=on,file=' + str(opt.squashfs.resolve())),
                 '-device', 'virtio-blk-device,drive=disk', '-display', 'none', '-serial', 'stdio',
                 '-monitor', 'none', '-no-reboot']
    log_path = outdir / 'serial.log'
    started = time.monotonic()
    markers = {}
    bench_json = None
    vm = None
    try:
        with log_path.open('wb') as log:
            vm = subprocess.Popen(qemu_args, stdout=log, stderr=subprocess.STDOUT)
            deadline = started + opt.timeout_s
            while time.monotonic() < deadline:
                time.sleep(1.0)
                log.flush()
                text = log_path.read_bytes().decode('utf-8', 'replace')
                for name, pattern in (('base-open', 'stage=desktop.base-open'),
                                      ('image-verified', 'stage=desktop.image-verified'),
                                      ('media-ready', 'stage=desktop.media-ready'),
                                      ('mount-ready', 'stage=desktop.mount-ready'),
                                      ('x11-ready', 'stage=desktop.x11-ready'),
                                      ('desktop-failed', 'stage=desktop.failed')):
                    if name not in markers and pattern in text:
                        line = next((l for l in text.splitlines() if pattern in l), '')
                        elapsed = re.search(r'elapsed=(\S+)', line)
                        seconds = None
                        if elapsed:
                            seconds = parse_go_duration(elapsed.group(1))
                        markers[name] = {'wall_s': round(time.monotonic() - started, 2), 'elapsed_s': seconds}
                match = re.search(r'Z50-UI-BENCH (\{.*)', text)
                if match:
                    bench_json = json.loads(match.group(1))
                    break
                if vm.poll() is not None:
                    break
                if b'Kernel panic' in text.encode('utf-8', 'replace') or 'stage=desktop.failed' in text:
                    break
    finally:
        if vm is not None:
            if vm.poll() is None:
                vm.terminate()
                try:
                    vm.wait(15)
                except subprocess.TimeoutExpired:
                    vm.kill()
        server.shutdown()
        server.server_close()
    duration = round(time.monotonic() - started, 2)
    tail = log_path.read_bytes()[-3500:].decode('utf-8', 'replace') if log_path.exists() else ''
    result = {
        'label': opt.label,
        'mode': 'card' if opt.card else 'direct',
        'duration_s': duration,
        'ok': bench_json is not None,
        'boot': {'markers': markers, 'qemu_wall_to_bench_s': markers.get('x11-ready', {}).get('wall_s')},
        'bench': bench_json,
        'meta': {
            'kernel': {'path': str(opt.kernel), **stat_hash(opt.kernel)},
            'initrd_source': {'path': str(opt.initrd), **stat_hash(opt.initrd)},
            'squashfs': {'path': str(opt.squashfs), **stat_hash(opt.squashfs)} if opt.squashfs else None,
            'media_metadata_stripped': media_stripped,
            'media_parts_injected': bool(media_injected),
            'host_timeout_s': opt.timeout_s,
            'qemu_args': qemu_args,
        },
        'screenshots': sorted(p.name for p in outdir.glob('*.png')),
    }
    if bench_json is None:
        result['serial_tail'] = tail
    (outdir / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'ok': result['ok'], 'duration_s': duration,
                      'boot_markers': {k: v['wall_s'] for k, v in markers.items()}}, indent=1))
    raise SystemExit(0 if bench_json is not None else 1)


if __name__ == '__main__':
    main()
