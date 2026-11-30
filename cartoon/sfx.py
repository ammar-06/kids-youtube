"""Tiny sound-effects synth + mixer (no samples needed, all generated, so no licence issues).

    from sfx import mix
    mix("song.wav", [("splash", 12.3), ("pop", 20.1, 0.5)], "out.wav")   # (kind, time, gain=1)
kinds: whoosh pop splash ding vroom snap boing woof honk sparkle zzz tick bubble
"""
import numpy as np
from scipy.io import wavfile

SR = 44100


def _env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def _noise(n, seed=0):
    return np.random.RandomState(seed).randn(n)


def _lp(x, k):
    """simple one-pole low-pass, k in (0,1): smaller = darker"""
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc)
        y[i] = acc
    return y


def make(kind):
    if kind == "whoosh":
        n = int(SR * 0.6)
        x = _noise(n, 1)
        t = np.linspace(0, 1, n)
        k = 0.02 + 0.25 * np.sin(np.pi * t) ** 2
        y = np.zeros(n)
        acc = 0.0
        for i in range(n):
            acc += k[i] * (x[i] - acc)
            y[i] = acc
        return y * np.sin(np.pi * t) * 1.4
    if kind == "pop":
        n = int(SR * 0.12)
        t = np.arange(n) / SR
        f = 900 - 5000 * t
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.03)
    if kind == "splash":
        n = int(SR * 0.7)
        x = _lp(_noise(n, 2), 0.35) * _env(n, 0.004, 0.18)
        b = _lp(_noise(n, 3), 0.12) * _env(n, 0.01, 0.3) * 0.8
        return (x + b) * 1.2
    if kind == "ding":
        n = int(SR * 1.2)
        t = np.arange(n) / SR
        return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1320, 0.6, 0.5), (2640, 0.3, 0.25), (3960, 0.15, 0.15))) * _env(n, 0.002, 2)
    if kind == "vroom":
        n = int(SR * 0.9)
        t = np.arange(n) / SR
        f = 70 + 60 * np.sin(np.pi * t / 0.9) + 6 * np.sin(2 * np.pi * 9 * t)
        ph = np.cumsum(f) / SR
        saw = 2 * (ph % 1) - 1
        return _lp(saw, 0.2) * np.sin(np.pi * t / 0.9) * 0.9
    if kind == "snap":
        n = int(SR * 0.08)
        return _lp(_noise(n, 4), 0.6) * _env(n, 0.001, 0.012) * 1.4
    if kind == "boing":
        n = int(SR * 0.45)
        t = np.arange(n) / SR
        f = 180 + 300 * np.exp(-t / 0.08) + 40 * np.sin(2 * np.pi * 12 * t)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.004, 0.18)
    if kind == "woof":
        n = int(SR * 0.22)
        t = np.arange(n) / SR
        f = 420 - 900 * t
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        return (tone * 0.6 + _lp(_noise(n, 5), 0.3) * 0.4) * _env(n, 0.006, 0.08)
    if kind == "honk":
        n = int(SR * 0.35)
        t = np.arange(n) / SR
        sq = np.sign(np.sin(2 * np.pi * 440 * t)) + np.sign(np.sin(2 * np.pi * 554 * t))
        return _lp(sq, 0.25) * _env(n, 0.01, 0.3) * 0.5
    if kind == "sparkle":
        n = int(SR * 0.7)
        t = np.arange(n) / SR
        out = np.zeros(n)
        for k, f in enumerate((2093, 2637, 3136, 4186)):
            s = int(k * 0.08 * SR)
            tt = t[: n - s]
            out[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.15) * 0.4
        return out
    if kind == "zzz":
        n = int(SR * 0.8)
        t = np.arange(n) / SR
        return _lp(_noise(n, 6), 0.08) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t)) * np.sin(np.pi * t / 0.8) * 0.8
    if kind == "tick":
        n = int(SR * 0.04)
        return np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * _env(n, 0.001, 0.01)
    if kind == "bubble":
        n = int(SR * 0.15)
        t = np.arange(n) / SR
        f = 500 + 2500 * t / 0.15
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.003, 0.05)
    raise ValueError(kind)


_cache = {}


def mix(song, events, out, level=0.22):
    sr, y = wavfile.read(song)
    if y.dtype.kind == "i":
        y = y.astype(np.float32) / np.iinfo(y.dtype).max
    y = y.astype(np.float32)
    if y.ndim == 1:
        y = y[:, None]
    for ev in events:
        kind, t = ev[0], ev[1]
        g = ev[2] if len(ev) > 2 else 1.0
        if kind not in _cache:
            s = make(kind)
            _cache[kind] = s / (np.abs(s).max() + 1e-9)
        s = _cache[kind]
        if sr != SR:
            idx = np.arange(0, len(s), SR / sr).astype(int)
            s = s[idx[idx < len(s)]]
        i = int(t * sr)
        if i >= len(y):
            continue
        j = min(len(y), i + len(s))
        y[i:j] += (s[: j - i] * level * g)[:, None]
    peak = np.abs(y).max()
    if peak > 0.98:
        y = y * (0.98 / peak)
    wavfile.write(out, sr, (y * 32767).astype(np.int16))
    return out
