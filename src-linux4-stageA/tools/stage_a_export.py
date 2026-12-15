"""Produce a v32-only update after run4 has completed both boot paths and QEMU."""
from pathlib import Path
import hashlib
import json
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ('RETRO/PLAYER.TGZ', 'INITRD.GZ', 'Z50.DTB', 'LNXSTG.BIN', 'SAPP.BIN')
KEEP = ('ZIMAGE', 'WIFI4V.BIN', 'SURF4V.TGZ', 'APPS4Z.BIN')


def manifest(path):
    entries = {}
    for line in path.read_text(encoding='ascii').splitlines():
        checksum, name = line.split('  ', 1)
        if name in entries:
            raise ValueError('Duplicate filename in manifest: ' + name)
        entries[name] = checksum
    return entries


def digest(data):
    return hashlib.sha256(data).hexdigest()


def finalize(dest):
    source = ROOT / 'tools/v32-SHA256.txt'
    if digest(source.read_bytes()) != '80883121a2eda064b4abff2b1c54cb7a1af09ae05b5549e7f73f5ea0ed3e2b8f':
        raise ValueError('Expected original v32 manifest')
    base = manifest(source)
    new = manifest(dest / 'SHA256.txt')
    meta = json.loads((dest / 'boot_info.json').read_bytes())
    expected = dict(version='v4z', retro_release=33, audio_update='stage-A',
                    audio='wm8962-pio33', snes_mix_hz=16020, snes_queue_frames=1280,
                    speaker_hz=16000, speaker_nice=-8, early_lcd='early4', power_off='exmcu27',
                    speaker_sha256='8fe901009528cfed4f641a80565ec6497d3cb7f03615e906ea87fcf0e9b7ec5b',
                    retro_sha256=new['RETRO/PLAYER.TGZ'])
    for key, value in expected.items():
        if meta.get(key) != value:
            raise ValueError('Unexpected boot metadata: ' + key)
    for name in PAYLOAD + KEEP:
        if digest((dest / name).read_bytes()) != new[name]:
            raise ValueError('Release checksum: ' + name)
    for name in KEEP:
        if new[name] != base[name]:
            raise ValueError('Unexpected change to v32: ' + name)
    with tarfile.open(dest / 'RETRO/PLAYER.TGZ', 'r:gz') as archive:
        core = archive.extractfile('snes25').read()
        if core != (ROOT / 'runs/retro1/snes25').read_bytes():
            raise ValueError('Packed Snes9x differs from tested program')
    changed = [name for name in PAYLOAD if new[name] != base[name]]
    if set(changed) != set(PAYLOAD):
        raise ValueError('Missing updates to the v32 boot set')
    target = ROOT / 'updates' / dest.name
    target.mkdir(parents=True)
    out = target / 'Z50-33A-from-v32.zip'
    tmp = out.with_suffix('.part')
    with zipfile.ZipFile(tmp, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for name in changed:
            # Keep the archive reproducible across paths and Windows time zones.
            entry = zipfile.ZipInfo(name, date_time=(2026,12,15,0,0,0))
            z.writestr(entry, (dest / name).read_bytes(),
                       compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)
    with zipfile.ZipFile(tmp) as z:
        if z.namelist() != changed or any(digest(z.read(n)) != new[n] for n in changed):
            raise ValueError('Failed to read back the update')
    (target / 'SHA256.txt').write_text(''.join(
        f'{new[n]}  {n}\n' for n in changed), encoding='ascii')
    tmp.replace(out)
    return out
