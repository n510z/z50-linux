"""Stage A of the Z50 SNES sound fix: Snes9x mixes at 16020 Hz instead of 32040 Hz.

The speaker path plays 16 kHz mono anyway (mono31 decimates 32040 -> 16000), so mixing at
32040 Hz is wasted work. 16020 = 32040/2 keeps every soundux ratio exact.

usage: python -B apply_stageA.py <linux4-root> [--check]
  Patches four text files of a linux4 tree in place. Every edit asserts exactly one match,
  so a second run or a changed tree stops with an error and changes nothing.
  --check only verifies that the edits apply (writes nothing).
"""
import sys
from pathlib import Path

EDITS = [
    ('tools/retro1/snes/build.py',
     "    p.write_text('extern int z50_pcm_enabled(void);\\n'+src.replace('   audio_upload_samples();','   if (z50_pcm_enabled()) audio_upload_samples();'),encoding='utf8')",
     "    # Stage A: mix at 16020 Hz (half of 32040); the speaker path is 16 kHz mono.\n"
     "    assert src.count('#define AUDIO_SAMPLE_RATE 32040')==1\n"
     "    src=src.replace('#define AUDIO_SAMPLE_RATE 32040','#define AUDIO_SAMPLE_RATE 16020')\n"
     "    p.write_text('extern int z50_pcm_enabled(void);\\n'+src.replace('   audio_upload_samples();','   if (z50_pcm_enabled()) audio_upload_samples();'),encoding='utf8')"),
    ('tools/retro1/snes/front.c',
     'if(!open27(32040))mark("snes.pcm-off");',
     'if(!open27(16020))mark("snes.pcm-off");'),
    ('tools/retro1/snes/audio_queue31.h',
     ' * Keep ~80 ms at 32040 Hz. The queue lives only in the running game. */\nenum { CAP31=2560 };',
     ' * Keep ~80 ms at 16020 Hz. The queue lives only in the running game. */\nenum { CAP31=1280 };'),
    ('userspace/quick/pcm27.h',
     'if((rate!=32040 && rate!=48000)||access(Z50_PCM31,W_OK))return 0;',
     'if((rate!=16020 && rate!=32040 && rate!=48000)||access(Z50_PCM31,W_OK))return 0;'),
    ('userspace/quick/resample31.h',
     'out[n++]=(int16_t)(s->rate==48000?s->sum/48000:s->sum/32040);',
     'out[n++]=(int16_t)(s->sum/(int)s->rate);'),
]


def patch_text(text, old, new, name):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f'{name}: expected 1 match, found {n}: {old[:60]!r}')
    return text.replace(old, new)


def main(root, check=False):
    root = Path(root)
    out = {}
    for rel, old, new in EDITS:
        p = root / rel
        text = out.get(p) or p.read_bytes().decode('utf8')
        if 'AUDIO_SAMPLE_RATE 16020' in text:
            raise SystemExit(f'{rel}: Stage A is already applied')
        out[p] = patch_text(text, old, new, rel)
    if check:
        print('STAGE-A-CHECK-PASS', len(EDITS))
        return
    for p, text in out.items():
        p.write_bytes(text.encode('utf8'))
        print('patched', p)
    print('STAGE-A-APPLIED', len(EDITS))


if __name__ == '__main__':
    main(sys.argv[1], '--check' in sys.argv[2:])
