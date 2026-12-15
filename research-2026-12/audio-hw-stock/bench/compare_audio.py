"""Compare the 16 kHz mono output of the v32 path (out-m1.s16) and Stage A (out-m2.s16).
Prints RMS, best-lag correlation, the strongest spectral peaks and the level of the
difference signal; writes both as WAV files for listening.  usage: compare_audio.py <dir> [json]"""
import json
import sys
import wave
from pathlib import Path

import numpy as np


def load(p):
    return np.frombuffer(Path(p).read_bytes(), dtype='<i2').astype(np.float64)


def peaks(x, rate=16000, n=8):
    w = np.hanning(len(x))
    s = np.abs(np.fft.rfft(x * w))
    f = np.fft.rfftfreq(len(x), 1 / rate)
    idx = []
    for i in np.argsort(s)[::-1]:
        if all(abs(f[i] - f[j]) > 30 for j in idx):
            idx.append(i)
        if len(idx) == n:
            break
    return sorted(round(float(f[i]), 1) for i in idx)


def main(d, out=None):
    d = Path(d)
    a, b = load(d / 'out-m1.s16'), load(d / 'out-m2.s16')
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    best = (-2.0, 0)
    for lag in range(-8, 9):
        x, y = (a[lag:], b[:n - lag]) if lag >= 0 else (a[:n + lag], b[-lag:])
        c = float(np.corrcoef(x, y)[0, 1])
        best = max(best, (c, lag))
    c, lag = best
    x, y = (a[lag:], b[:n - lag]) if lag >= 0 else (a[:n + lag], b[-lag:])
    g = float(np.dot(x, y) / np.dot(y, y))
    diff = x - g * y
    rms = lambda v: float(np.sqrt(np.mean(v * v)))
    res = dict(samples=n, seconds=round(n / 16000, 3), rms_v32=round(rms(a), 1), rms_stageA=round(rms(b), 1),
               corr=round(c, 4), lag=lag, gain=round(g, 4),
               diff_db=round(20 * np.log10(rms(diff) / rms(x)), 1),
               peaks_v32=peaks(a), peaks_stageA=peaks(b))
    print(json.dumps(res, indent=1))
    for name, v in (('v32-32040.wav', a), ('stageA-16020.wav', b)):
        with wave.open(str(d / name), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(np.clip(v, -32768, 32767).astype('<i2').tobytes())
    if out:
        Path(out).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
