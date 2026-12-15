"""Build RETRO3 on the published 33B.2 base. Windows x64, Python 3.12. No card I/O."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
RELEASES = HERE.parent / 'releases/linux'
SDK = RELEASES / 'build-kit-stageB2'
CARD = RELEASES / 'Z50-Linux-33B2-RETRO3-FULL'
BASE = RELEASES / 'updates/03-33B2-from-33B'
FIXED = ('ZIMAGE', 'WIFI4V.BIN', 'SURF4V.TGZ', 'APPS4Z.BIN')
CHANGE = ('SAPP.BIN', 'LNXSTG.BIN', 'INITRD.GZ', 'Z50.DTB', 'RETRO/PLAYER.TGZ')
SRC_HASH = 'c8fe0f8f2be7fc07a66f5db53d2e0464fafca478be55a659c32b6fa704f6fec2'
BASE_HASH = '11934e3afbb108cfb9151e1461a42d6f8908c61b79361396cd54c25450ef1bb1'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def copy(src, dst, expected=None):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    if expected and digest(dst) != expected:
        raise ValueError(f'SHA-256 mismatch for {src}')


def finish(out, expected, layers):
    # The nine-file update assumes that the two desktop layers are already on the card.
    for name, (source, checksum) in layers.items():
        copy(source, out / 'card' / name, checksum)
        expected[name] = checksum
    for name, value in expected.items():
        if digest(out / 'card' / name) != value:
            raise ValueError(f'Build differs from 20261216-005907 in {name}')
    (out / 'SHA256.txt').write_text(''.join(f'{h}  {name}\n' for name, h in expected.items()), encoding='ascii')
    full = out / 'Z50-Linux-33B2-RETRO3-desktop.zip'
    with zipfile.ZipFile(full, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for name in expected:
            method = zipfile.ZIP_STORED if name in layers else zipfile.ZIP_DEFLATED
            z.write(out / 'card' / name, name, compress_type=method)
    with zipfile.ZipFile(full) as z:
        for name, value in expected.items():
            with z.open(name) as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != value:
                    raise ValueError(f'ZIP verification failed for {name}')
    (out / 'ZIP-SHA256.txt').write_text(f'{digest(full)}  {full.name}\n', encoding='ascii')
    print('RETRO3-CARD-PASS 11/11', out, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk-root', type=Path, default=HERE.parents[1] / 'linux4-stageB2',
                        help='original linux4-stageB2 tree for Zig and optional QEMU images')
    parser.add_argument('--zig-wheel', type=Path, help='ziglang 0.13.0 Windows x64 wheel')
    parser.add_argument('--qemu', action='store_true', help='run the PAL and NTSC audio tests')
    parser.add_argument('--out', type=Path, help='new output directory, defaults to a fresh temp folder')
    parser.add_argument('--restore', action='store_true', help='package existing binaries without a compiler')
    args = parser.parse_args()
    if args.restore and args.qemu:
        parser.error('--qemu requires a build. Omit --restore.')
    runs = args.sdk_root / 'runs'
    wheel = args.zig_wheel or runs / 'v4/zig.whl'
    if not args.restore and not wheel.is_file():
        parser.error(f'Zig not found at {wheel}. Supply --zig-wheel PATH (ziglang 0.13.0 win_amd64).')
    if args.qemu and not shutil.which('ffmpeg'):
        parser.error('--qemu requires ffmpeg in PATH')
    out = args.out.resolve() if args.out else Path(tempfile.mkdtemp(prefix='z50-retro3-'))
    if args.out:
        out.mkdir(parents=True, exist_ok=False)
    print('Output:', out, flush=True)
    hashes = json.loads((SDK / 'kit/sha256.json').read_text(encoding='utf-8'))
    expected = {line.split()[1]: line.split()[0] for line in (CARD / 'SHA256.txt').read_text().splitlines()}
    if set(expected) != set(FIXED + CHANGE):
        raise ValueError('Unexpected reference manifest')
    layers = {}
    for name in ('DESK3D.SFS', 'MEDIA3D.SFS'):
        source = RELEASES / 'desktop-layers-33B2' / name
        if not source.is_file():
            source = runs / 'v3d/release' / name
        if not source.is_file():
            parser.error(f'Layer missing: {source}. Supply --sdk-root PATH to linux4-stageB2.')
        layers[name] = source, hashes['runs/v3d/release/' + name]
    if args.restore:
        for name, checksum in expected.items():
            copy(CARD / 'card' / name, out / 'card' / name, checksum)
        finish(out, expected, layers)
        return
    with tempfile.TemporaryDirectory(prefix='retro3-build-') as tmp:
        work = Path(tmp)
        copy(wheel, work / 'runs/v4/zig.whl', hashes['runs/v4/zig.whl'])
        copy(BASE / 'Z50-33B2-from-33B.zip', work / 'release/Z50-33B2-from-33B.zip', BASE_HASH)
        copy(BASE / 'SHA256.txt', work / 'release/SHA256.txt')
        copy(RELEASES / 'sources/RETRO3-sources.zip', work / 'src.zip', SRC_HASH)
        copy(SDK / 'kit/include.zip', work / 'kit/include.zip', hashes.get('kit/include.zip'))
        for name in FIXED:
            copy(CARD / 'card' / name, work / 'runs/v4z/release' / name, expected[name])
        copy(work / 'runs/v4z/release/ZIMAGE', work / 'runs/v4z/Image')
        if args.qemu:
            for name in ('v3d/HOME95.IMG', 'v3d/release/DESK3D.SFS', 'v3d/release/MEDIA3D.SFS'):
                copy(runs / name, work / 'runs' / name, hashes['runs/' + name])
            shutil.copytree(SDK / 'kit/qemu', work / 'kit/qemu')
        shutil.copytree(SDK / 'py', work / 'py')
        for name in ('tools', 'userspace'):
            shutil.copytree(HERE / 'src-linux4-stageB2' / name, work / name)
        for name in ('v4', 'v3d'):
            shutil.copytree(HERE / 'research-2026-12/stageB2-runs' / name, work / 'runs' / name,
                            dirs_exist_ok=True)
        with zipfile.ZipFile(work / 'src.zip') as z:
            z.extractall(work)
        env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
        def run(*cmd):
            subprocess.run([work / 'py/python.exe', '-B', '-u', *cmd], cwd=work, env=env, check=True)
        run('tools/sega/build.py')
        update, = (work / 'sega-builds').glob('*/Z50-RETRO3-from-33B2.zip')
        with zipfile.ZipFile(update) as z:
            if sorted(z.namelist()) != sorted(CHANGE):
                raise ValueError('Unexpected update files')
            z.extractall(out / 'card')
        for name in FIXED:
            copy(work / 'runs/v4z/release' / name, out / 'card' / name, expected[name])
        finish(out, expected, layers)
        shutil.copytree(update.parent, out / 'update')
        if args.qemu:
            for extra in ([], ['--ntsc']):
                run('tools/test_retro3.py', update, *extra)


if __name__ == '__main__':
    main()
