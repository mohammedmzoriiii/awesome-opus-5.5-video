"""Old-cartoon finish pass applied to a whole composed frame (numpy + Pillow)."""
import numpy as np
from PIL import Image, ImageFilter

_noise_cache = {}


def _lowfreq(h, w, seed, scale=48):
    key = (h, w, seed, scale)
    if key not in _noise_cache:
        r = np.random.default_rng(seed)
        small = r.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        _noise_cache[key] = np.asarray(im).astype(np.float32) / 255.0 - 0.5
    return _noise_cache[key]


def finish(img, t=0.0, grain_seed=0, vignette=0.32):
    """img: PIL RGB. t: seconds (drives slow mottling). Returns PIL RGB."""
    img = img.convert("RGB")
    w, h = img.size
    # 1) soften ink ~1px, then unsharp r5 60% -> faint pale rim on strokes
    a = img.filter(ImageFilter.GaussianBlur(0.9))
    a = a.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
    # 2) colour channels blurred more than brightness, shifted 2px off-register
    ycc = a.convert("YCbCr")
    Y, Cb, Cr = ycc.split()
    Cb = Cb.filter(ImageFilter.GaussianBlur(2.2))
    Cr = Cr.filter(ImageFilter.GaussianBlur(2.2))
    Cb = Image.fromarray(np.roll(np.asarray(Cb), 2, axis=1))
    Cr = Image.fromarray(np.roll(np.asarray(Cr), -2, axis=1))
    a = Image.merge("YCbCr", (Y, Cb, Cr)).convert("RGB")
    arr = np.asarray(a).astype(np.float32) / 255.0
    # 3) slow slight mottling of flat fills (two drifting low-freq fields)
    s = 0.5 + 0.5 * np.sin(t * 0.7)
    m = _lowfreq(h, w, 11) * (1 - s) + _lowfreq(h, w, 23) * s
    m2 = _lowfreq(h, w, 37, 160)
    arr = arr * (1 + 0.045 * m[..., None] + 0.03 * m2[..., None])
    # 4) gentle bloom
    lum = arr.mean(axis=2)
    bright = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * arr
    bl = Image.fromarray((np.clip(bright, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 60))
    arr = arr + 0.22 * np.asarray(bl).astype(np.float32) / 255.0
    # 5) warm tone
    arr = arr * np.array([1.035, 1.0, 0.94], np.float32)
    # 6) blacks lifted to deep brown
    brown = np.array([0.12, 0.065, 0.045], np.float32)
    arr = brown + arr * (1 - brown)
    # 7) light vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx / w - 0.5) ** 2 * 1.4 + (yy / h - 0.5) ** 2) ** 0.5
    arr = arr * (1 - vignette * np.clip(d - 0.25, 0, 1)[..., None] ** 1.5 * 2.2)
    # 8) fine grain, brightness only
    r = np.random.default_rng(grain_seed)
    gr = r.normal(0, 0.018, (h, w)).astype(np.float32)
    arr = arr + gr[..., None]
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
