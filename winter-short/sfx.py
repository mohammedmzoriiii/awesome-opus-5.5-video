"""Synthesised sound effects (no pack supplied): whoosh, swish, sting, hit, chime, pop, splash.
Each event's peak sits on its impact frame. Mixed under the voice."""
import numpy as np

SR = 24000


def _env(n, a=0.01, d=0.3, peak_at=None):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)


def noise(n, seed):
    return np.random.default_rng(seed).normal(0, 1, n)


def lowpass(x, k):
    k = max(1, int(k))
    return np.convolve(x, np.ones(k) / k, mode="same")


def whoosh(seed=0, dur=0.42, bright=1.0):
    n = int(dur * SR)
    x = noise(n, seed)
    t = np.linspace(0, 1, n)
    # sweep: progressively less low-passing then more (filter opening and closing)
    y = np.zeros(n)
    for i, k in enumerate([40, 24, 14, 9, 14, 24, 40]):
        seg = slice(int(i * n / 7), int((i + 1) * n / 7))
        y[seg] = lowpass(x, k / bright)[seg]
    env = np.sin(np.pi * t) ** 2 * (0.6 + 0.4 * t)
    return y * env * 3.2, int(0.62 * n)  # peak offset


def swish(seed=0):
    y, p = whoosh(seed, 0.22, 1.6)
    return y * 0.55, p


def hit(seed=0, f=70):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 30)))) * np.exp(-t * 12)
    click = lowpass(noise(n, seed), 3) * np.exp(-t * 90) * 0.6
    return (body + click) * 0.9, int(0.004 * SR)


def sting(seed=0, base=220):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    y = sum(np.sign(np.sin(2 * np.pi * base * r * t)) * 0.18 for r in (1, 1.189, 1.414, 2.0))  # tense chord stab
    y = lowpass(y, 6) * np.exp(-t * 4) * np.minimum(1, t / 0.008)
    return y * 0.9, int(0.01 * SR)


def chime(seed=0, base=1046):
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    y = 0
    for i, r in enumerate((1, 1.5, 2.0, 2.52)):
        y = y + np.sin(2 * np.pi * base * r * (t - i * 0.05).clip(0)) * np.exp(-(t - i * 0.05).clip(0) * 5) * (t > i * 0.05) * 0.25
    return y, int(0.01 * SR)


def pop(seed=0, f=600):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (f * t + 900 * t * t)) * np.exp(-t * 40)
    return y * 0.7, int(0.003 * SR)


def splash(seed=0):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    y = lowpass(noise(n, seed), 2) * np.exp(-t * 6) * np.minimum(1, t / 0.02)
    y += sum(np.sin(2 * np.pi * f * t) * np.exp(-(t - d).clip(0) * 30) * (t > d) * 0.2 for f, d in ((900, 0.05), (1300, 0.12), (700, 0.2)))
    return y * 0.7, int(0.03 * SR)


def boing(seed=0):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    return y * 0.8, int(0.01 * SR)


KINDS = dict(whoosh=whoosh, swish=swish, hit=hit, sting=sting, chime=chime, pop=pop, splash=splash, boing=boing)


def mix_events(events, total, gain=0.2):
    """events: [(t_peak_seconds, kind, kwargs)]"""
    out = np.zeros(int((total + 1.5) * SR))
    for i, (tp, kind, kw) in enumerate(events):
        y, peak = KINDS[kind](seed=i, **kw)
        y = y / (np.abs(y).max() + 1e-9)
        s = int(tp * SR) - peak
        if s < 0:
            y, s = y[-s:], 0
        e = min(len(out), s + len(y))
        out[s:e] += y[: e - s] * kw.get("_vol", 1.0) if False else y[: e - s]
    return out * gain
