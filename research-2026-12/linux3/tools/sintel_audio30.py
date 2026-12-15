"""Restore the 17..35 s soundtrack without changing any Z50 AVC packets."""
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
import av
import numpy as np

root = Path(__file__).resolve().parents[1] / 'runs'
src = root / 'v4x/sintel_trailer-1080p.mp4'
video = root / 'v4y/SINTEL1080.MP4'
out = root / 'audio30/SINTEL-MUSIC.MOV'
rate = 48000
start, stop = 17*rate, 35*rate

def soundtrack():
    samples = np.empty((stop-start, 2), dtype='<i2')
    n = 0
    with av.open(str(src)) as m:
        convert = av.AudioResampler(format='s16', layout='stereo', rate=rate)
        for f in m.decode(audio=0):
            for a in convert.resample(f):
                i = round(a.pts*a.time_base*rate)
                lo, hi = max(i, start), min(i+a.samples, stop)
                if hi <= lo:
                    continue
                assert lo == n+start
                samples[n:hi-start] = a.to_ndarray().reshape(-1, 2)[lo-i:hi-i]
                n = hi-start
            if n == len(samples):
                break
    assert n == len(samples)
    return samples

def mux(pcm):
    hashes = []
    with av.open(str(video)) as m, av.open(str(out), 'w', format='mov') as dest:
        dest.metadata.update(title='Sintel - Z50 motion and sound test',
            artist='Blender Foundation',copyright='Blender Foundation, CC BY 3.0',
            comment='https://durian.blender.org/ | CC BY 3.0 | trailer excerpt 17-35 s, Z50 MVY12, original soundtrack')
        v = dest.add_stream_from_template(m.streams.video[0])
        v.time_base = Fraction(1,12288)
        a = dest.add_stream('pcm_s16le', rate=rate)
        a.layout = 'stereo'
        for q in m.demux(video=0):
            if not q.size:
                continue
            i = len(hashes)*2000
            assert q.pts*q.time_base == Fraction(i,rate)
            hashes.append(sha256(bytes(q)).digest())
            q.stream = v
            dest.mux(q)
            f = av.AudioFrame.from_ndarray(pcm[i:i+2000].reshape(1,-1),format='s16',layout='stereo')
            f.sample_rate, f.time_base, f.pts = rate, Fraction(1,rate), i
            for p in a.encode(f):
                dest.mux(p)
        for p in a.encode(None):
            dest.mux(p)
    with av.open(str(out)) as m:
        assert len(hashes)==432 and hashes==[sha256(bytes(p)).digest() for p in m.demux(video=0) if p.size]
    with av.open(str(out)) as m:
        assert m.duration==18000000 and m.streams.audio[0].codec_context.codec_tag=='sowt'
        assert pcm.tobytes()==b''.join(f.to_ndarray().tobytes() for f in m.decode(audio=0))
    print('AVC identical',len(hashes),'frames, PCM stereo 48 kHz',len(pcm),'frames verified')
    print('RMS dBFS',round(10*np.log10(np.mean((pcm.astype(float)/32768)**2)),2))
    print('bytes',out.stat().st_size,'sha256',sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':
    mux(soundtrack())
