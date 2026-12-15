"""Produce a v33B-only update after run4 has completed both boot paths and QEMU."""
from pathlib import Path
import hashlib
import json
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ('RETRO/PLAYER.TGZ', 'INITRD.GZ', 'Z50.DTB', 'LNXSTG.BIN', 'SAPP.BIN')
KEEP = ('ZIMAGE','WIFI4V.BIN', 'SURF4V.TGZ', 'APPS4Z.BIN')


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
    source = ROOT / 'tools/v33B-SHA256.txt'
    if digest(source.read_bytes()) != '997a7bca60737b24d4e14f2455ab969918c2c306114d0b72f240966ad96c59bc':
        raise ValueError('Expected original v33B manifest')
    base = manifest(source)
    new = manifest(dest / 'SHA256.txt')
    meta = json.loads((dest / 'boot_info.json').read_bytes())
    expected = dict(version='v4z', retro_release=33, audio_update='stage-B2',
                    audio='wm8962-dma33b', snes_mix_hz=16020, snes_queue_frames=1280,
                    speaker_hz=16000, dma_timer_ms=4, volume_default=20, volume_max=30, early_lcd='early4', power_off='exmcu27',
                    speaker_sha256=digest((ROOT/'runs/v4z/speaker31').read_bytes()),
                    retro_sha256=new['RETRO/PLAYER.TGZ'])
    for key, value in expected.items():
        if meta.get(key) != value:
            raise ValueError('Unexpected boot metadata: ' + key)
    if set(base)!=set(new) or not all(b'nikon,z50-pcm-dma' in (dest/n).read_bytes() for n in ('ZIMAGE','Z50.DTB')) or b' z50pcm_probe' not in (dest/'System.map').read_bytes():
        raise ValueError('Missing kernel DMA support or unexpected release layout')
    for name in new:
        if digest((dest / name).read_bytes()) != new[name]:
            raise ValueError('Release checksum: ' + name)
    for name in KEEP:
        if new[name] != base[name]:
            raise ValueError('Unexpected change to v33B: ' + name)
    with tarfile.open(dest / 'RETRO/PLAYER.TGZ', 'r:gz') as archive:
        core = archive.extractfile('snes25').read()
        if core != (ROOT / 'runs/retro1/snes25').read_bytes():
            raise ValueError('Packed Snes9x differs from tested program')
    changed = [name for name in PAYLOAD if new[name] != base[name]]
    if set(changed) != set(PAYLOAD):
        raise ValueError('Missing updates to the v33B boot set')
    target = ROOT / 'updates' / dest.name
    target.mkdir(parents=True)
    out = target / 'Z50-33B2-from-33B.zip'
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
