"""Timing, camera, rig, per-frame rendering, whips and captions."""
import math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import kit
from kit import *
from cast import CAST
import sets as S
from render import svg_doc, rasterize
from finish import finish

FW, FH, FPS = 1080, 1920, 30
CAP_FONT = "/usr/share/fonts/truetype/comfortaa/Comfortaa-Bold.ttf"
CAP_YELLOW = (255, 226, 26)


# ------------------------------------------------------------------ easing / acting
def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def spr(t, t0, a, b, k=9.0, w=20.0):
    """Pose change that snaps in one frame and overshoots on a spring."""
    if t < t0:
        return a
    d = t - t0
    return b + (a - b) * math.exp(-k * d) * math.cos(w * d)


def seq(t, keys):
    """keys: [(t, value), ...] -> value of last key <= t."""
    v = keys[0][1]
    for tk, val in keys:
        if t >= tk:
            v = val
    return v


def blinkify(t, expr, seed=0, every=2.1):
    """Natural blink: closed for ~0.1s every couple of seconds (only from calm faces)."""
    ph = (t + seed * 0.73) % every
    if expr in ("neutral", "sick", "smug") and ph < 0.1:
        return "blink"
    return expr


def breathe(t, rate=0.9, amp=1.0):
    return amp * math.sin(t * rate * 2 * math.pi)


# ------------------------------------------------------------------ rig
HAND_AT = {"toma": (4, 286), "pell": (0, 318), "rose": (0, 220)}


def figure(name, x, y, sc, expr="neutral", arms=(6, -6), poses=("open", "open"), head_rot=0.0, head_dy=0.0,
           lean=0.0, look=(0, 0), held=(None, None), t=0.0, shiver=0.0, breath=1.0, front_arm_over=True):
    """Jointed cut-out: body, each arm on its own pivot, one head per expression.
    (x,y) is the neck pivot in set coords."""
    c = CAST[name]
    hx, hy = c["head_off"]
    (lx, ly), (rx, ry) = c["sh"]
    hxp, hyp = HAND_AT[name]
    b = breathe(t, 0.45, 1.0) * breath
    sx = shiver * math.sin(t * 70)

    def arm(side, ang, lit, pose, hold):
        a = c["arm"](side, 0, lit, pose)
        if hold:
            a += g(hold, f"translate({hxp},{hyp}) rotate({-ang:.1f})")
        return g(a, f"rotate({ang:.1f})")

    out = g(arm(1, arms[1], False, poses[1], held[1]), f"translate({rx},{ry + b})")
    out += g(c["body"](), f"translate(0,{b * 0.4:.2f}) scale(1,{1 + 0.006 * b:.4f})")
    out += g(c["head"](expr, look), f"translate({hx + sx},{hy + head_dy + b * 1.4:.2f}) rotate({head_rot:.1f}, 0, 160)")
    out += g(arm(-1, arms[0], True, poses[0], held[0]), f"translate({lx},{ly + b})")
    return g(out, f"translate({x},{y}) rotate({lean:.2f},0,700) scale({sc})")


def head_only(name, x, y, sc, expr, rot=0.0, look=(0, 0), t=0.0):
    b = breathe(t, 0.45, 1.5)
    return g(CAST[name]["head"](expr, look), f"translate({x},{y + b:.1f}) rotate({rot:.1f},0,160) scale({sc})")


# ------------------------------------------------------------------ background life
def snowfall(t, seed=0, n=60, x0=0, x1=S.W, y0=0, y1=S.H, col=S.SNOW, op=0.9):
    R = rng("snow", seed)
    s = ""
    for k in range(n):
        vx, vy = R.uniform(-20, 20), R.uniform(60, 140)
        x = x0 + (R.uniform(0, x1 - x0) + vx * t + 18 * math.sin(t * 1.3 + k)) % (x1 - x0)
        y = y0 + (R.uniform(0, y1 - y0) + vy * t) % (y1 - y0)
        s += dot(x, y, R.uniform(2.5, 5.5), col, op)
    return s


def motes(t, seed=0, region=(0, 0, 900, 1400), n=26):
    x0, y0, x1, y1 = region
    R = rng("motes", seed)
    s = ""
    for k in range(n):
        x = x0 + (R.uniform(0, x1 - x0) + 14 * t * R.uniform(-1, 1)) % (x1 - x0)
        y = y0 + (R.uniform(0, y1 - y0) - 10 * t) % (y1 - y0)
        s += dot(x, y, R.uniform(1.6, 3.2), "#fff6dc", 0.35 + 0.3 * math.sin(t * 2 + k))
    return s


def set_life(name, t):
    if name == "bedroom":
        s = snowfall(t, 1, 26, 170, 690, 420, 1000)
        s += f'<circle cx="1060" cy="1560" r="{300 + 12 * math.sin(t * 5)}" fill="{S.GLOW}" fill-opacity="{0.06 + 0.03 * math.sin(t * 7):.3f}"/>'
        return s
    if name == "kitchen":
        return snowfall(t, 2, 22, 760, 1220, 380, 900) + S.steam(t, 3, 1300, 1180, 4, 40, 0.5)
    if name == "pharmacy":
        return motes(t, 4)
    if name == "street":
        return S.birds(t, 1) + S.birds(t + 3, 2, 3, 600, 500) + snowfall(t, 5, 90)
    if name == "bathroom":
        return S.steam(t, 1, 500, 1300) + S.steam(t + 1.7, 2, 700, 900, 5, 400, 0.35)
    return ""


_SET_CACHE = {}


def set_layers(name):
    if name not in _SET_CACHE:
        _SET_CACHE[name] = S.SETS[name]()
    return _SET_CACHE[name]


# ------------------------------------------------------------------ camera
def clamp_cam(cx, cy, z):
    z = max(z, 0.86)
    hw, hh = FW / 2 / z, FH / 2 / z
    cx = min(max(cx, hw), S.W - hw)
    cy = min(max(cy, hh), S.H - hh)
    return cx, cy, z


def cam_tf(cx, cy, z, p=1.0):
    """Camera matrix for a layer with parallax factor p."""
    pcx = S.W / 2 + (cx - S.W / 2) * p
    pcy = S.H / 2 + (cy - S.H / 2) * p
    pz = 1 + (z - 1) * p
    return f"translate({FW / 2},{FH / 2}) scale({pz:.4f}) translate({-pcx:.2f},{-pcy:.2f})"


def cam_path(tl, dur, a, b, drift=6.0):
    """Ease from cam a to b over the shot, plus a never-still drift."""
    u = ease(tl / max(dur, 0.01))
    cx, cy, z = (lerp(a[i], b[i], u) for i in range(3))
    cx += drift * math.sin(tl * 1.1)
    cy += drift * 0.6 * math.cos(tl * 0.9)
    return clamp_cam(cx, cy, z)


# ------------------------------------------------------------------ captions
_font_cache = {}


def font(size):
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(CAP_FONT, size)
    return _font_cache[size]


def burn_caption(img, text, dim=False, y=1480):
    if not text:
        return img
    d = ImageDraw.Draw(img, "RGBA")
    size = 104 if len(text) < 14 else 88
    f = font(size)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=10)
    w = bb[2] - bb[0]
    if w > FW - 80:
        size = int(size * (FW - 80) / w)
        f = font(size)
        bb = d.textbbox((0, 0), text, font=f, stroke_width=10)
        w = bb[2] - bb[0]
    x = (FW - w) / 2 - bb[0]
    a = 115 if dim else 255
    d.text((x + 4, y + 7), text, font=f, fill=(23, 11, 8, int(a * 0.6)), stroke_width=10, stroke_fill=(23, 11, 8, int(a * 0.6)))
    d.text((x, y), text, font=f, fill=CAP_YELLOW + (a,), stroke_width=9, stroke_fill=(23, 11, 8, a))
    return img


# ------------------------------------------------------------------ frame
def render_frame(shot, tl, tg, caption=None, dim=False):
    """shot: dict(set, cam(tl)->(cx,cy,z), draw(tl)->svg in set coords, cu bool, fg_only bool)."""
    cx, cy, z = shot["cam"](tl)
    name = shot["set"]
    L = set_layers(name)
    bg = ""
    bg += g(L["sky"], cam_tf(cx, cy, z, 0.35))
    bg += g(L["back"] + set_life(name, tg), cam_tf(cx, cy, z, 0.88))
    beh = shot["draw_behind"](tl) if shot.get("draw_behind") else ""
    bg += g(beh + L["mid"] + L.get("heater", ""), cam_tf(cx, cy, z, 1.0))
    bgim = rasterize(svg_doc(FW, FH, bg)).convert("RGB")
    if shot.get("cu"):
        bgim = bgim.filter(ImageFilter.GaussianBlur(7))
    fg = shot["draw"](tl)
    if fg:
        fgim = rasterize(svg_doc(FW, FH, g(fg, cam_tf(cx, cy, z, 1.0))))
        if shot.get("fg_front"):
            fgim = Image.alpha_composite(fgim, rasterize(svg_doc(FW, FH, g(shot["fg_front"](tl), cam_tf(cx, cy, z, 1.12)))))
        bgim = Image.alpha_composite(bgim.convert("RGBA"), fgim).convert("RGB")
    out = finish(bgim, tg, grain_seed=int(tg * FPS))
    return burn_caption(out, caption, dim)


def whip(img, strength, kind="blur", direction=1):
    """Blur-whip (directional smear) or zoom-whip (radial smear)."""
    if strength <= 0.01:
        return img
    a = np.asarray(img).astype(np.float32)
    acc = np.zeros_like(a)
    n = 9
    if kind == "blur":
        span = int(260 * strength)
        for k in range(n):
            acc += np.roll(a, direction * int(span * k / (n - 1)), axis=1)
        return Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8))
    w, h = img.size
    for k in range(n):
        sc = 1 + 0.12 * strength * k / (n - 1)
        im = img.resize((int(w * sc), int(h * sc)), Image.BILINEAR)
        l, t = (im.width - w) // 2, (im.height - h) // 2
        acc += np.asarray(im.crop((l, t, l + w, t + h))).astype(np.float32)
    return Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ word timing
def time_words(script_lines, wps=3.5, lead=0.25, tail=0.6):
    """No audio yet: spread words across the read by length (3.5 wps average, tiny pauses at punctuation).
    Returns list of (shot_id, word, t0, t1)."""
    words = []
    for sid, text in script_lines:
        for w in text.replace("Vitamin D", "Vitamin\u00a0D").split(" "):
            words.append((sid, w))
    weights = [len(re.sub(r"[^A-Za-z0-9]", "", w)) + 2.2 for _, w in words]
    total = len(words) / wps
    pauses = [0.16 if w[-1] in ".:" else (0.07 if w[-1] == "," else 0.0) for _, w in words]
    speech = total - sum(pauses)
    scale = speech / sum(weights)
    out = []
    t = lead
    for (sid, w), wt, p in zip(words, weights, pauses):
        d = wt * scale
        out.append((sid, w, t, t + d))
        t += d + p
    return out, t + tail


def chunk_captions(words):
    """1-3 word chunks, breaking at punctuation, timed to the spoken words."""
    chunks = []
    cur = []
    for sid, w, t0, t1 in words:
        cur.append((w, t0, t1))
        nxt_len = len("".join(x[0] for x in cur))
        if len(cur) == 3 or w[-1] in ".,:" or (len(cur) == 2 and nxt_len > 9) or (len(cur) == 1 and nxt_len > 11):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        t0 = c[0][1]
        t1 = chunks[i + 1][0][1] if i + 1 < len(chunks) else c[-1][2] + 0.5
        text = " ".join(x[0] for x in c).upper().rstrip(",:.")
        out.append((text, t0, t1))
    return out
