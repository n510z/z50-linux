"""Add early4 and power27 to the already tested v4z kit export, after all v4z tests."""
import sys, json, shutil, subprocess, gzip, hashlib
from pathlib import Path
import early1, early2, early3
from build_v4z import verify_z,ROOT,records
from build_v4 import check_stage

def export(dest):
    verify_z(dest)
    early1.src=early2.src=dest
    ram=(dest/'INITRD.GZ').read_bytes()
    files={n:b for n,_,b in records(gzip.decompress(ram))}
    archive=ROOT/'runs/retro1/PLAYER.TGZ'
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest.encode() not in files['etc/z50-desktop/mount.sh'] or b'/opt/z50/retro' not in files['etc/z50-desktop/jwmrc']:
        raise ValueError('missing Retro in initrd')
    pre='etc/z50-desktop/'
    checks=[
        (pre+'jwmrc','label=" Games "'.encode()),
        (pre+'jwmrc',b'<Key mask="A" key="F4">close</Key>'),
        (pre+'mount.sh',b'-snes_faust.renderer mt'),
        (pre+'mount.sh',b'-video.fs 1'),
        ('init',b'off27 ON -> OFF'),('init',b'stage=off.card-barrier'),
        ('init',b'/retro-mode'),('init',b'/retro-tap'),('init',b'stage=retro.lcd'),('init',b'lch29=%d'),('init',b'snes-lch29'),
        (pre+'mount.sh',b'-snes_faust.xscalefs 1'),(pre+'bluetooth.py',b'stage=bt.ready')]
    for name,token in checks:
        if token not in files[name]:raise ValueError('Retro 29 missing '+name+' '+repr(token))
    from retro1.lang27 import english,apps
    if b'/snes27' not in files['init'] or b'.z50-ru' not in files[pre+'mount.sh']:raise ValueError('missing update 29')
    if b'/dev/z50pad' in files[pre+'mount.sh'] or b'stage=input.pad28' not in files['init']:raise ValueError('stale pad routing')
    for app in apps:
        if app!='retro' and files[pre+app]!=(ROOT/'runs/retro1'/app).read_bytes():raise ValueError('stale '+app)
    if files[pre+'bluetooth.py']!=english((ROOT/'tools/retro1/bluetooth.py').read_text(encoding='utf8')).encode():
        raise ValueError('stale Bluetooth panel')
    if not (dest/'APPS4Z.BIN').read_bytes().endswith((ROOT/'runs/v4z/movie').read_bytes()):
        raise ValueError('stale player')
    speaker=(ROOT/'runs/v4z/speaker31').read_bytes()
    if len(speaker)<1024 or speaker not in files['init'] or b'stage=speaker32.ready' not in files['init']:
        raise ValueError('Missing embedded PCM helper or service')
    for name in ('media','media-ru','quick','quick-ru','snes25'):
        if b'/run/z50-control/pcm31' not in (ROOT/'runs/retro1'/name).read_bytes():
            raise ValueError('missing PCM client '+name)
    stage,stub,layout=early3.build(True)
    out=early3.out
    out.mkdir(exist_ok=True,parents=True)
    (out/'LNXSTG.BIN').write_bytes(stage)
    (out/'SAPP.BIN').write_bytes(stub)
    subprocess.run([sys.executable,'-B',str(ROOT/'tools/test_early1.py'),'--early4',str(dest)],check=True)
    meta=json.loads((dest/'boot_info.json').read_bytes())
    for name,body in [('SAPP.BIN',stub),('LNXSTG.BIN',stage)]:
        (dest/name).write_bytes(body)
        meta[Path(name).stem+'_bytes']=len(body)
        meta[Path(name).stem+'_sha256']=hashlib.sha256(body).hexdigest()
    meta.update(power_off='exmcu27',early_lcd='early4',retro_release=33,retro_sha256=digest,audio='wm8962-dma33b',speaker_sha256=hashlib.sha256(speaker).hexdigest(),
                audio_update='stage-B2', snes_mix_hz=16020, snes_queue_frames=1280, speaker_hz=16000, dma_timer_ms=4, fallback='PIO', dma_device='/dev/z50pcm', volume_default=20, volume_max=30, speaker_nice=0, fallback_nice=-8)
    (dest/'boot_info.json').write_text(json.dumps(meta,indent=2))
    (dest/'RETRO').mkdir(exist_ok=True)
    shutil.copyfile(archive,dest/'RETRO/PLAYER.TGZ')
    for d in ['NES','SEGA','SNES']:(dest/'ROMS'/d).mkdir(exist_ok=True,parents=True)
    if hashlib.sha256((dest/'RETRO/PLAYER.TGZ').read_bytes()).hexdigest()!=digest:raise ValueError('archive copy')
    verify_z(dest)
    print('RETRO-EXPORT-PASS')
if __name__=='__main__':export(Path(sys.argv[1]).resolve())
