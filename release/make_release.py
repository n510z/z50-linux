#!/usr/bin/env python3
"""Assemble the GitHub Release of the Nikon Z50 Linux SD-card kit.

Usage:
    python release/make_release.py KIT_DIR [-o OUT_DIR] [-n NAME] [--timestamp STAMP]

KIT_DIR   a kit folder built by build_lcd_release.py (it must contain manifest.json,
          prepare-card.ps1 and every file listed under "card_root" of the manifest).
OUT_DIR   where the folder <NAME>/, the archive <NAME>.zip and SHA256SUMS.txt are written
          (default: release/ next to this script). Existing files there are overwritten.
NAME      archive base name (default: z50-linux-kit-<kit folder name>).
STAMP     timestamp for the archive entries, YYYY-MM-DDTHH:MM:SS (UTC). Default: the
          SOURCE_DATE_EPOCH environment variable, else the modification time of manifest.json.

What it does:
  1. verifies every card file of KIT_DIR against manifest.json (size and SHA-256);
  2. copies the card files, manifest.json and prepare-card.ps1 into OUT_DIR/<NAME>/ and writes
     OUT_DIR/<NAME>/SHA256SUMS.txt (one line per file, sorted by name);
  3. packs that folder into OUT_DIR/<NAME>.zip: entries in sorted order, data stored
     uncompressed (the kit is already gzip/squashfs/zip inside), one timestamp for all entries,
     so the same kit gives the same archive on any machine;
  4. writes OUT_DIR/SHA256SUMS.txt with the SHA-256 of the archive.

The kit's release/, src/ and src-desktop/ folders are not packed: the sources are in the git
tree, and release/ repeats the kernel and the initramfs. Standard library only. The script never
touches a camera or an SD card.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import zipfile

CHUNK = 1 << 20
HERE = Path(__file__).resolve().parent
META = ('manifest.json', 'prepare-card.ps1')


def digest_file(path):
    """SHA-256 and size of a file, read once in chunks."""
    h = hashlib.sha256()
    size = 0
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(CHUNK), b''):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def copy_with_digest(src, dst):
    """Copy src to dst and return (sha256, size) of the copied bytes."""
    h = hashlib.sha256()
    size = 0
    with open(src, 'rb') as fin, open(dst, 'wb') as fout:
        for chunk in iter(lambda: fin.read(CHUNK), b''):
            h.update(chunk)
            size += len(chunk)
            fout.write(chunk)
    return h.hexdigest(), size


def load_kit(kit):
    """Check the kit folder against its manifest; return the ordered list of files to pack."""
    manifest_path = kit / 'manifest.json'
    if not manifest_path.is_file():
        raise SystemExit(f'{manifest_path} not found: give the kit folder built by build_lcd_release.py')
    card = json.loads(manifest_path.read_text(encoding='utf-8')).get('card_root')
    if not isinstance(card, dict) or not card:
        raise SystemExit(f'{manifest_path}: no "card_root" section')
    names = sorted(card)
    for name in names:
        spec = card[name]
        path = kit / name
        if '/' in name or '\\' in name or name in ('.', '..'):
            raise SystemExit(f'manifest lists a path instead of a card-root file: {name}')
        if not path.is_file():
            raise SystemExit(f'kit file missing: {path}')
        got, size = digest_file(path)
        if got != spec['sha256'].lower() or size != spec['bytes']:
            raise SystemExit(f'kit file does not match the manifest: {path} '
                             f'(sha256 {got}, {size} bytes; manifest {spec["sha256"]}, {spec["bytes"]} bytes)')
    for name in META:
        if not (kit / name).is_file():
            raise SystemExit(f'kit file missing: {kit / name}')
    return names + list(META)


def timestamp_of(kit, explicit):
    if explicit:
        try:
            return datetime.datetime.strptime(explicit, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            raise SystemExit('--timestamp must be YYYY-MM-DDTHH:MM:SS')
    epoch = os.environ.get('SOURCE_DATE_EPOCH')
    if epoch:
        try:
            return datetime.datetime.fromtimestamp(int(epoch), datetime.timezone.utc)
        except (ValueError, OverflowError, OSError):
            raise SystemExit('SOURCE_DATE_EPOCH must be a Unix time in seconds')
    return datetime.datetime.fromtimestamp((kit / 'manifest.json').stat().st_mtime, datetime.timezone.utc)


def zip_time(stamp):
    """ZIP timestamps start at 1980: clamp anything older."""
    stamp = max(stamp, datetime.datetime(1980, 1, 1, tzinfo=datetime.timezone.utc))
    return (stamp.year, stamp.month, stamp.day, stamp.hour, stamp.minute, stamp.second)


def write_text(path, text):
    """ASCII text with LF line endings on every platform (hash files must not depend on the OS)."""
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def assemble(kit, out, name, explicit_stamp):
    kit = kit.resolve()
    out = out.resolve()
    stamp = timestamp_of(kit, explicit_stamp)
    files = load_kit(kit)
    folder = out / name
    if folder.resolve() == kit or kit.is_relative_to(folder.resolve()):
        raise SystemExit('the output folder must not contain (or be) the kit folder')
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f'{folder} exists and is not empty: remove it or choose another --name')
    folder.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name_ in files:
        hashes[name_] = copy_with_digest(kit / name_, folder / name_)
    listing = ''.join(f'{hashes[n][0]}  {n}\n' for n in sorted(hashes))
    write_text(folder / 'SHA256SUMS.txt', listing)
    archive = out / (name + '.zip')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        for n in sorted(hashes) + ['SHA256SUMS.txt']:
            info = zipfile.ZipInfo(name + '/' + n, date_time=zip_time(stamp))
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = 3          # Unix: the same header fields on every build host
            info.external_attr = 0o100644 << 16
            with open(folder / n, 'rb') as fin, z.open(info, 'w') as fout:
                shutil.copyfileobj(fin, fout, CHUNK)
    zip_sha, zip_size = digest_file(archive)
    write_text(out / 'SHA256SUMS.txt', f'{zip_sha}  {archive.name}\n')
    print(f'folder : {folder}  ({len(hashes)} kit files, {sum(v[1] for v in hashes.values())} bytes)')
    print(f'archive: {archive}  {zip_size} bytes  sha256 {zip_sha}')
    print(f'checksums: {folder / "SHA256SUMS.txt"} (per file), {out / "SHA256SUMS.txt"} (archive)')
    return folder, archive


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('kit', type=Path, help='kit folder built by build_lcd_release.py')
    parser.add_argument('-o', '--out', type=Path, default=HERE, help='output directory (default: release/)')
    parser.add_argument('-n', '--name', help='archive base name (default: z50-linux-kit-<kit folder name>)')
    parser.add_argument('--timestamp', help='archive timestamp YYYY-MM-DDTHH:MM:SS (UTC)')
    args = parser.parse_args()
    name = args.name or 'z50-linux-kit-' + args.kit.resolve().name.removeprefix('linux-')
    if not name or any(c in name for c in '/\\:*?"<>|') or name in ('.', '..'):
        raise SystemExit('invalid archive name')
    assemble(args.kit, args.out, name, args.timestamp)


if __name__ == '__main__':
    try:
        main()
    except OSError as error:
        sys.exit(f'{error.filename}: {error.strerror}' if error.filename else str(error))
