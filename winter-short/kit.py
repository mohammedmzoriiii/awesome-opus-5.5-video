"""Hand-inked cartoon cel kit: every line is a filled variable-width polygon.

All drawing returns SVG fragments (strings). No SVG stroke is ever used.
"""
import math, random, zlib
from contextlib import contextmanager

# ---------------------------------------------------------------- palette (locked)
INK = "#170b08"        # warm sepia-black
FINE = "#4d140a"       # finest strokes, dark red, slightly see-through
COBALT = "#2c48a0"     # blue
COBALT_D = "#1d2c68"   # blue in shadow
PERI = "#7c86c9"       # blue-violet day shadow (tint of the blue)
SKIN = "#ee8a6b"       # salmon, whole cast
SKIN_SH = "#c25f4e"    # skin where something throws shade
SKIN_LT = "#ffb89c"    # skin where fat/bone catches light
CREAM = "#f3e4c4"      # pale
CREAM_SH = "#c9b9b9"   # pale in shade (lilac-grey)
LILAC = "#d9cdec"      # eye whites
GOLD = "#dca232"
GOLD_SH = "#a8741f"
RED = "#b8342a"
RED_SH = "#7e2020"
MOUTH = "#3b0f0c"
TONGUE = "#e0605a"
GUM = "#e98a92"

PALETTE = [("Cobalt", COBALT), ("Salmon skin", SKIN), ("Cream", CREAM),
           ("Gold", GOLD), ("Red", RED)]
SKIN_TONES = [("Skin shade", SKIN_SH), ("Skin", SKIN), ("Skin light", SKIN_LT)]

LW = 1.0          # global line-width multiplier (set per render scale)
_WARPS = []       # stack of point warps (jaw drop etc.)


def rng(*key):
    """Fixed seed from a name -> identical redraw every frame."""
    return random.Random(zlib.crc32(repr(key).encode()))


@contextmanager
def warp(fn):
    _WARPS.append(fn)
    try:
        yield
    finally:
        _WARPS.pop()


def _w(p):
    x, y = p
    for f in _WARPS:
        x, y = f(x, y)
    return (x, y)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def jaw_warp(y0, y1, drop, cx=0.0, widen=0.0):
    """Everything below y0 moves down, fully by y1: chin, jowls and beard go with it."""
    def f(x, y):
        s = smoothstep(y0, y1, y)
        return (cx + (x - cx) * (1 + widen * s), y + drop * s)
    return f


# ---------------------------------------------------------------- geometry
def catmull(pts, closed=False, n=7):
    pts = [_w(p) for p in pts]
    if len(pts) < 3:
        if len(pts) == 2:
            (x0, y0), (x1, y1) = pts
            return [(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8) for i in range(9)]
        return pts
    m = len(pts)
    if closed:
        quads = [(pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]) for i in range(m)]
    else:
        P = [pts[0]] + pts + [pts[-1]]
        quads = [(P[i - 1], P[i], P[i + 1], P[i + 2]) for i in range(1, len(P) - 2)]
    out = []
    for p0, p1, p2, p3 in quads:
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t +
                                    (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def fmt(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


def _normals(P):
    N = []
    for i in range(len(P)):
        a = P[max(0, i - 1)]
        b = P[min(len(P) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        N.append((-dy / L, dx / L))
    return N


def ink(pts, w=4.0, seed=0, taper=(0.2, 0.3), wob=0.7, col=None, op=None, blunt=0.15):
    """Dip-pen stroke: Catmull-Rom smoothed, pressure-swelled, tapered, wobbly."""
    R = rng("ink", seed, len(pts))
    P = catmull(pts)
    if len(P) < 2:
        return ""
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))
    tot = L[-1] or 1
    N = _normals(P)
    ph, ph2, f = R.random() * 6.3, R.random() * 6.3, R.uniform(1.2, 2.6)
    ww = w * LW
    left, right = [], []
    for i, p in enumerate(P):
        t = L[i] / tot
        pres = 0.78 + 0.22 * math.sin(t * math.pi * f + ph) + 0.12 * math.sin(L[i] / 9 + ph2)
        a = min(1, t / taper[0]) if taper[0] else 1
        b = min(1, (1 - t) / taper[1]) if taper[1] else 1
        tap = blunt + (1 - blunt) * (min(a, b) ** 0.65)
        hw = max(0.18, ww * pres * tap / 2)
        wo = wob * LW * math.sin(L[i] / 23 + ph) * 0.8
        x, y = p[0] + N[i][0] * wo, p[1] + N[i][1] * wo
        left.append((x + N[i][0] * hw, y + N[i][1] * hw))
        right.append((x - N[i][0] * hw * (0.85 + 0.15 * math.cos(t * 7 + ph)), y - N[i][1] * hw))
    poly = left + right[::-1]
    if col is None:
        col = FINE if ww < 2.3 else INK
        if op is None and ww < 2.3:
            op = 0.82
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<path d="{fmt(poly)}" fill="{col}"{o}/>'


def straight_closed(pts, step=36):
    pts = [_w(p) for p in pts]
    out = []
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return out


def jitter_closed(pts, seed, amt=1.2, smooth=True):
    R = rng("jit", seed)
    P = catmull(pts, closed=True) if smooth else straight_closed(pts)
    out = []
    ph = R.random() * 6.3
    for i, (x, y) in enumerate(P):
        j = amt * (math.sin(i * 0.9 + ph) * 0.6 + R.uniform(-0.5, 0.5))
        out.append((x + j, y + j * 0.7))
    return out


def shape(pts, fill, seed=0, w=3.6, outline=True, jit=1.0, op=None, breaks=2, ow=None, smooth=True):
    """Flat-filled hand-cut shape with an inked outline in 1-3 overlapping pen strokes."""
    P = jitter_closed(pts, seed, jit, smooth)
    o = f' fill-opacity="{op}"' if op is not None else ""
    s = f'<path d="{fmt(P)}" fill="{fill}"{o}/>'
    if outline:
        s += outline_strokes(P, seed, w if ow is None else ow, breaks)
    return s


def outline_strokes(P, seed, w, breaks=2):
    R = rng("ol", seed)
    n = len(P)
    if n < 6:
        return ""
    k = max(1, breaks)
    start = R.randrange(n)
    seg = n / k
    out = ""
    for i in range(k):
        a = int(start + i * seg)
        b = int(start + (i + 1) * seg + R.uniform(1, 4))
        pts = [P[j % n] for j in range(a, b + 1, 2)]
        # bypass warp (already applied) by passing raw
        out += _ink_raw(pts, w, (seed, i))
    return out


def _ink_raw(pts, w, seed):
    saved = list(_WARPS)
    _WARPS.clear()
    try:
        return ink(pts, w, seed, taper=(0.12, 0.12), wob=0.5)
    finally:
        _WARPS.extend(saved)


def ell(cx, cy, rx, ry, n=14, lump=0.04, seed=0, rot=0.0):
    R = rng("ell", seed)
    out = []
    cr, sr = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + R.uniform(-lump, lump)
        x, y = rx * math.cos(a) * k, ry * math.sin(a) * k
        out.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return out


def arc(cx, cy, rx, ry, a0, a1, n=9):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def dot(x, y, r=1.6, col=INK, op=None):
    x, y = _w((x, y))
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * LW:.2f}" fill="{col}"{o}/>'


def g(content, tf=""):
    return f'<g transform="{tf}">{content}</g>' if tf else f"<g>{content}</g>"


# ---------------------------------------------------------------- texture kit
def ticks(region, n, L=6, ang=0.4, seed=0, w=1.7, spread=0.6, col=None):
    """Short pen ticks scattered in an ellipse region (cx,cy,rx,ry)."""
    cx, cy, rx, ry = region
    R = rng("ticks", seed)
    s = ""
    for i in range(n):
        a, r = R.random() * 6.283, math.sqrt(R.random())
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        an = ang + R.uniform(-spread, spread)
        l = L * R.uniform(0.6, 1.2)
        s += ink([(x, y), (x + math.cos(an) * l, y + math.sin(an) * l)], w, (seed, i), taper=(0.3, 0.6), wob=0, col=col)
    return s


def dots(region, n, r=1.4, seed=0, col=INK, op=0.75):
    cx, cy, rx, ry = region
    R = rng("dots", seed)
    s = ""
    for i in range(n):
        a, rr = R.random() * 6.283, math.sqrt(R.random())
        s += dot(cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a), r * R.uniform(0.6, 1.2), col, op)
    return s


def dash_row(p0, p1, step=9, L=5, w=1.8, seed=0, ang=None, col=None):
    """Row of small dashes: knit, wool, fur."""
    x0, y0 = p0
    x1, y1 = p1
    D = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(D / step))
    base = math.atan2(y1 - y0, x1 - x0)
    a = base + math.pi / 2 if ang is None else ang
    R = rng("dash", seed)
    s = ""
    for i in range(n):
        t = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        aa = a + (0.45 if i % 2 else -0.45) + R.uniform(-0.15, 0.15)
        l = L * R.uniform(0.8, 1.1)
        s += ink([(x - math.cos(aa) * l / 2, y - math.sin(aa) * l / 2), (x + math.cos(aa) * l / 2, y + math.sin(aa) * l / 2)],
                 w, (seed, i), taper=(0.35, 0.35), wob=0, col=col)
    return s


def knit(x0, y0, x1, y1, rows, seed=0, curve=0.0, col=None, step=10):
    s = ""
    for r in range(rows):
        y = y0 + (y1 - y0) * (r + 0.5) / rows
        s += dash_row((x0, y), (x1, y + curve), step=step, L=6, seed=(seed, r), col=col)
    return s


def fur(pts, seed=0, L=7, w=1.8, out=1):
    """Fur ticks along a contour, pointing outward."""
    P = catmull(pts)
    N = _normals(P)
    R = rng("fur", seed)
    s = ""
    for i in range(0, len(P), 2):
        x, y = P[i]
        nx, ny = N[i]
        l = L * R.uniform(0.6, 1.2) * out
        s += _ink_raw([(x - nx * l * 0.3, y - ny * l * 0.3), (x + nx * l + R.uniform(-2, 2), y + ny * l)], w, (seed, i))
    return s


def crack(x, y, L, ang, seed=0, depth=3, w=2.2):
    R = rng("crack", seed)
    pts = [(x, y)]
    for i in range(5):
        ang += R.uniform(-0.5, 0.5)
        x += math.cos(ang) * L / 5
        y += math.sin(ang) * L / 5
        pts.append((x, y))
    s = ink(pts, w, ("c", seed), taper=(0.05, 0.6))
    if depth > 0:
        for k in range(2):
            j = R.randrange(1, 5)
            s += crack(pts[j][0], pts[j][1], L * 0.45, ang + R.choice([-0.9, 0.9]), (seed, k), depth - 1, w * 0.7)
    return s


def masonry(x0, y0, x1, y1, bh=34, bw=70, seed=0, col=None):
    """Broken course lines + head joints, with gaps."""
    R = rng("mason", seed)
    s = ""
    row = 0
    y = y0 + bh
    while y < y1:
        x = x0
        while x < x1:
            l = R.uniform(bw * 0.6, bw * 1.4)
            if R.random() > 0.25:
                s += ink([(x + 4, y + R.uniform(-1.5, 1.5)), (min(x1, x + l - 6), y + R.uniform(-1.5, 1.5))], 1.9, (seed, row, x), col=col)
            x += l
        xs = x0 + (bw / 2 if row % 2 else 0)
        while xs < x1:
            if R.random() > 0.3:
                s += ink([(xs, y - bh + 4), (xs + R.uniform(-1, 1), y - 4)], 1.7, (seed, "v", row, xs), col=col)
            xs += bw * R.uniform(0.85, 1.15)
        y += bh
        row += 1
    return s


def grain(x0, y0, x1, y1, n=30, seed=0, col=None, vertical=True):
    R = rng("grain", seed)
    s = ""
    for i in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        l = R.uniform(6, 14)
        if vertical:
            s += ink([(x, y), (x + R.uniform(-1, 1), y + l)], 1.5, (seed, i), col=col)
        else:
            s += ink([(x, y), (x + l, y + R.uniform(-1, 1))], 1.5, (seed, i), col=col)
    return s


def scroll(cx, cy, r, seed=0, col=None, w=2.0):
    """Brocade scroll: little spiral with a leaf tick."""
    pts = []
    for i in range(14):
        a = i * 0.55
        rr = r * (1 - i / 16)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return ink(pts, w, ("scroll", seed), col=col) + ink([(cx - r, cy), (cx - r * 1.6, cy - r * 0.6)], w * 0.8, ("sl", seed), col=col)


def flower(cx, cy, r, fill, seed=0, centre=GOLD):
    s = ""
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        s += shape(ell(cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6, r * 0.5, r * 0.33, 10, 0.05, (seed, k), a),
                   fill, (seed, k), w=1.6, breaks=1)
    s += shape(ell(cx, cy, r * 0.28, r * 0.28, 8), centre, (seed, "c"), w=1.4, breaks=1)
    return s


def medallion(cx, cy, r, seed=0, fill=GOLD, col=None):
    s = shape(ell(cx, cy, r, r, 14, 0.02, seed), fill, seed, w=2)
    s += ink(arc(cx, cy, r * 0.62, r * 0.62, 0, 340, 12), 1.6, (seed, "a"), col=col)
    for k in range(8):
        a = k * math.pi / 4
        s += dot(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82, 1.4)
    return s


def sparkle(cx, cy, r, col="#fff6dc"):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.18
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return f'<path d="{fmt(pts)}" fill="{col}"/>'


# ---------------------------------------------------------------- face parts
def eye(cx, cy, r, state="open", look=(0.0, 0.0), lid=0.45, side=1, seed=0, skin=SKIN, slant=0.0):
    """Small eye, hooded lid, lilac white, thick lash line.
    states: open, closed, shock, angry, smug, sad, squint"""
    s = ""
    if state == "closed":
        s += ink([(cx - r * 1.1, cy - r * 0.1), (cx, cy + r * 0.35), (cx + r * 1.1, cy - r * 0.1)], 4.6, (seed, "cl"), taper=(0.15, 0.3))
        for k in range(3):
            x = cx - r * 0.6 + k * r * 0.6
            s += ink([(x, cy + r * 0.25), (x + side * 1.5, cy + r * 0.6)], 1.6, (seed, "lash", k))
        s += ink(arc(cx, cy - r * 0.2, r * 1.2, r * 0.9, 200, 340, 6), 1.8, (seed, "crease"))
        return s
    if state == "shock":
        R2 = r * 1.75
        s += shape(ell(cx, cy - r * 0.2, R2, R2 * 1.12, 16, 0.02, (seed, "w")), LILAC, (seed, "w"), w=3.0)
        s += dot(cx + look[0] * r * 0.3, cy - r * 0.2 + look[1] * r * 0.3, 2.3)
        return s
    ry = r * 0.82
    if state == "squint":
        ry = r * 0.45
    s += shape(ell(cx, cy, r, ry, 14, 0.03, (seed, "w")), LILAC, (seed, "w"), w=2.2, breaks=1)
    pr = r * (0.36 if state in ("angry",) else 0.48)
    px, py = cx + look[0] * r * 0.45, cy + look[1] * r * 0.3 + r * 0.08
    s += f'<g>{shape(ell(px, py, pr, pr * 1.05, 10, 0.03, (seed, "p")), INK, (seed, "p"), outline=False, jit=0.3)}</g>'
    s += dot(px - pr * 0.35, py - pr * 0.4, max(0.9, pr * 0.22), "#fff3e0")
    # hooded lid: skin shape covering the top
    lidf = {"open": lid, "angry": 0.62, "smug": 0.7, "sad": 0.58, "squint": 0.2}.get(state, lid)
    yl = cy - ry + 2 * ry * lidf
    tilt = {"angry": -side * r * 0.55, "sad": side * r * 0.5, "smug": side * r * 0.12}.get(state, 0.0) + slant
    lidpts = [(cx - r * 1.35, cy - ry * 1.6), (cx + r * 1.35, cy - ry * 1.6),
              (cx + r * 1.3, yl + tilt), (cx, yl - r * 0.12), (cx - r * 1.3, yl - tilt)]
    s += shape(lidpts, skin, (seed, "lid"), outline=False, jit=0.4)
    # thick lash line along lid edge
    s += ink([(cx - r * 1.25, yl - tilt + r * 0.1), (cx - r * 0.3, yl - r * 0.1 - tilt * 0.4), (cx + r * 0.5, yl - r * 0.1 + tilt * 0.4), (cx + r * 1.3, yl + tilt + r * 0.15)],
             5.2, (seed, "lash"), taper=(0.12, 0.25), blunt=0.3)
    # lid crease above
    s += ink([(cx - r * 1.0, yl - r * 0.55 - tilt * 0.6), (cx, yl - r * 0.75), (cx + r * 1.05, yl - r * 0.5 + tilt * 0.6)], 1.8, (seed, "cr"))
    # lower lid line
    s += ink(arc(cx, cy + ry * 0.1, r * 1.0, ry * 0.95, 20, 160, 7), 1.6, (seed, "low"))
    return s


def bags(cx, cy, r, n=2, seed=0):
    s = ""
    for k in range(n):
        s += ink(arc(cx, cy + r * 0.6 + k * r * 0.45, r * (1.05 + 0.15 * k), r * (0.55 + 0.1 * k), 25, 155, 7), 1.7, (seed, "bag", k))
    return s


def teeth_row(x0, x1, y, h, n, seed=0, down=True, gold=None):
    s = ""
    wdt = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * wdt
        c = GOLD if gold is not None and i == gold else CREAM
        hh = h * (0.85 + 0.15 * math.sin(i * 1.7))
        if down:
            pts = [(x + 0.5, y - 2), (x + wdt - 0.5, y - 2), (x + wdt - 1, y + hh * 0.8), (x + wdt / 2, y + hh), (x + 1, y + hh * 0.8)]
        else:
            pts = [(x + 0.5, y + 2), (x + wdt - 0.5, y + 2), (x + wdt - 1, y - hh * 0.8), (x + wdt / 2, y - hh), (x + 1, y - hh * 0.8)]
        s += shape(pts, c, (seed, i), w=1.5, breaks=1, jit=0.3)
        if c == GOLD:
            s += sparkle(x + wdt * 0.5, y + (hh * 0.4 if down else -hh * 0.4), wdt * 0.5)
    return s


def open_mouth(cx, cy, wdt, h, seed=0, lip=SKIN_SH, gold=None, shape_="o", nteeth=7):
    """Fully drawn open mouth: lip rim, dark interior, tongue, both teeth rows, one by one."""
    s = ""
    if shape_ == "o":       # shock / shout: tall
        outer = ell(cx, cy, wdt / 2, h / 2, 16, 0.05, (seed, "lip"))
        inner = ell(cx, cy + 1, wdt / 2 - 5, h / 2 - 5, 16, 0.04, (seed, "in"))
    else:                    # rectangular-ish shout (anger)
        outer = [(cx - wdt / 2, cy - h * 0.3), (cx, cy - h / 2), (cx + wdt / 2, cy - h * 0.3), (cx + wdt * 0.42, cy + h * 0.4), (cx, cy + h / 2), (cx - wdt * 0.42, cy + h * 0.4)]
        inner = [(x * 0.86 + cx * 0.14, y * 0.8 + cy * 0.2) for x, y in outer]
    s += shape(outer, lip, (seed, "lip"), w=3.4)
    s += shape(inner, MOUTH, (seed, "in"), outline=False, jit=0.4)
    # tongue
    s += shape(ell(cx + wdt * 0.05, cy + h * 0.28, wdt * 0.3, h * 0.17, 12, 0.05, (seed, "t")), TONGUE, (seed, "t"), w=1.6, breaks=1)
    s += ink([(cx + wdt * 0.05, cy + h * 0.2), (cx + wdt * 0.06, cy + h * 0.34)], 1.4, (seed, "tl"))
    # teeth rows clipped roughly to interior
    tw = wdt * 0.62
    s += teeth_row(cx - tw / 2, cx + tw / 2, cy - h / 2 + 6, h * 0.16, nteeth, (seed, "up"), True, gold)
    s += teeth_row(cx - tw * 0.4, cx + tw * 0.4, cy + h / 2 - 7, h * 0.12, max(4, nteeth - 2), (seed, "lo"), False)
    return s


def grin(cx, cy, wdt, h, seed=0, gold=None, lip=SKIN_SH, gums=True, nteeth=8):
    """Wide grin: crescent, gums over the top teeth."""
    s = ""
    outer = [(cx - wdt / 2, cy - h * 0.25), (cx - wdt * 0.25, cy - h * 0.05), (cx, cy), (cx + wdt * 0.25, cy - h * 0.05), (cx + wdt / 2, cy - h * 0.25),
             (cx + wdt * 0.35, cy + h * 0.55), (cx, cy + h * 0.8), (cx - wdt * 0.35, cy + h * 0.55)]
    s += shape(outer, MOUTH, (seed, "g"), w=3.2)
    if gums:
        s += shape([(cx - wdt * 0.42, cy - h * 0.18), (cx, cy + h * 0.02), (cx + wdt * 0.42, cy - h * 0.18), (cx + wdt * 0.38, cy + h * 0.1), (cx, cy + h * 0.2), (cx - wdt * 0.38, cy + h * 0.1)],
                   GUM, (seed, "gum"), outline=False, jit=0.3)
    s += teeth_row(cx - wdt * 0.36, cx + wdt * 0.36, cy + h * 0.12, h * 0.3, nteeth, (seed, "t"), True, gold)
    s += shape(ell(cx, cy + h * 0.6, wdt * 0.18, h * 0.1, 10), TONGUE, (seed, "tg"), outline=False)
    # dimples / cheek pushes
    s += ink(arc(cx - wdt / 2 - 4, cy - h * 0.2, 7, 12, 100, 250, 6), 2.0, (seed, "d1"))
    s += ink(arc(cx + wdt / 2 + 4, cy - h * 0.2, 7, 12, -70, 80, 6), 2.0, (seed, "d2"))
    return s


def smirk(cx, cy, wdt, seed=0, up=1.0):
    return ink([(cx - wdt / 2, cy - 2), (cx - wdt * 0.1, cy + 4), (cx + wdt * 0.3, cy + 1), (cx + wdt / 2 + 4, cy - 9 * up)], 3.8, (seed, "smk"), taper=(0.25, 0.2)) + \
        ink(arc(cx + wdt / 2 + 6, cy - 12 * up, 5, 8, -60, 90, 5), 1.8, (seed, "smk2"))


def frown(cx, cy, wdt, seed=0, deep=1.0):
    return ink([(cx - wdt / 2, cy + 6 * deep), (cx - wdt * 0.15, cy - 2 * deep), (cx + wdt * 0.2, cy - 2 * deep), (cx + wdt / 2, cy + 7 * deep)], 3.8, (seed, "frn"), taper=(0.2, 0.2))


def brow(cx, cy, wdt, ang, seed=0, w=6.0, barbed=True, col=INK, arch=0.0):
    """Solid bushy brow; ang>0 means inner end driven down (side-aware via sign)."""
    x0, x1 = cx - wdt / 2, cx + wdt / 2
    pts = [(x0, cy + ang), (cx, cy - 5 - arch), (x1, cy - ang)]
    s = ink(pts, w, (seed, "brow"), taper=(0.1, 0.5), blunt=0.25, col=col)
    if barbed:
        R = rng("barb", seed)
        for k in range(5):
            t = (k + 0.5) / 5
            x = x0 + (x1 - x0) * t
            y = cy + ang * (1 - 2 * t) - 5 * math.sin(math.pi * t) - arch * math.sin(math.pi * t)
            s += ink([(x, y - 1), (x + R.uniform(2, 5), y - R.uniform(4, 8))], 1.8, (seed, "bb", k), col=col)
    return s


# ---------------------------------------------------------------- hands
def finger(base, ang, L, wd, seed, fill, nail=True, bend=0.0, joints=2):
    """Padded finger: segment bulges, crease ticks at knuckles, short dark nail that stops at the tip."""
    bx, by = base
    pts = [(bx, by)]
    a = ang
    seg = L / 3
    for k in range(3):
        a += bend
        bx += math.cos(a) * seg
        by += math.sin(a) * seg
        pts.append((bx, by))
    P = catmull(pts, n=6)
    N = _normals(P)
    left, right = [], []
    n = len(P)
    for i, (x, y) in enumerate(P):
        t = i / (n - 1)
        bulge = 1 + 0.12 * math.sin(t * math.pi * 3) ** 2  # padded segments
        hw = wd / 2 * bulge * (1 - 0.25 * t)
        if t > 0.9:
            hw *= math.sqrt(max(0.05, (1 - t) / 0.1))
        left.append((x + N[i][0] * hw, y + N[i][1] * hw))
        right.append((x - N[i][0] * hw, y - N[i][1] * hw))
    poly = left + right[::-1]
    s = f'<path d="{fmt(poly)}" fill="{fill}"/>'
    s += _ink_raw(left, 2.4, (seed, "fl")) + _ink_raw(right[::-1] + [], 2.6, (seed, "fr"))
    s += _ink_raw([left[-2], P[-1], right[-2]], 2.6, (seed, "tip"))
    # knuckle crease ticks
    for k in (1, 2):
        i = min(n - 1, int(n * k / 3))
        x, y = P[i]
        nx, ny = N[i]
        s += _ink_raw([(x + nx * wd * 0.3, y + ny * wd * 0.3), (x - nx * wd * 0.3, y - ny * wd * 0.3)], 1.5, (seed, "kn", k))
    if nail:
        i = int(n * 0.86)
        x, y = P[i]
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = N[i]
        npts = [(x - nx * wd * 0.22, y - ny * wd * 0.22), (x + nx * wd * 0.22, y + ny * wd * 0.22),
                (x + nx * wd * 0.18 + dx * wd * 0.42, y + ny * wd * 0.18 + dy * wd * 0.42),
                (x - nx * wd * 0.18 + dx * wd * 0.42, y - ny * wd * 0.18 + dy * wd * 0.42)]
        s += f'<path d="{fmt(npts)}" fill="{SKIN_SH}"/>' + _ink_raw(npts + [npts[0]], 1.3, (seed, "nail"))
    return s


def hand(cx, cy, s=1.0, rot=0.0, lit=True, ring=False, pose="open", seed=0, flip=1):
    """Hand in local coords (palm centre), rotated, flip=-1 mirrors."""
    fill = SKIN if lit else SKIN_SH
    out = ""
    if pose == "fist":
        out += shape([(-28, -24), (26, -30), (34, 0), (26, 28), (-24, 30), (-34, 4)], fill, (seed, "palm"), w=3.4)
        for k in range(4):
            y = -24 + k * 15
            out += shape(ell(30, y + 6, 13, 8, 10, 0.05, (seed, "fk", k)), fill, (seed, "fk", k), w=2.4, breaks=1)
            out += ink([(20, y + 3), (26, y + 8)], 1.4, (seed, "kc", k))
        out += finger((-6, -26), -0.3, 40, 18, (seed, "th"), fill, True, 0.45)
        for k in range(4):
            out += dot(10, -18 + k * 14, 2.2, INK, 0.7)  # knuckle bumps
    elif pose.startswith("count"):
        n = int(pose[5:])
        out += shape([(-30, -22), (24, -30), (32, 4), (22, 32), (-22, 34), (-34, 6)], fill, (seed, "palm"), w=3.4)
        lens = [58, 66, 62, 50]
        for k in range(4):
            base = (-20 + k * 14, -24 - (3 if k in (1, 2) else 0))
            if k < n:
                out += finger(base, -math.pi / 2 - 0.3 + k * 0.2, lens[k], 16, (seed, "f", k), fill, True, 0.03)
            else:
                out += shape(ell(base[0], base[1] - 4, 9, 11, 8, 0.05, (seed, "fold", k)), fill, (seed, "fold", k), w=2.4, breaks=1)
                out += ink([(base[0] - 5, base[1] - 2), (base[0] + 5, base[1] - 2)], 1.4, (seed, "fc", k))
        if n >= 5:
            out += finger((-26, 0), math.pi + 0.9, 44, 19, (seed, "th"), fill, True, 0.1)
        else:
            out += finger((-26, 8), -0.1, 34, 18, (seed, "thf"), fill, True, 0.5)
        out += ink(arc(-4, 6, 18, 14, 200, 300, 6), 1.6, (seed, "palmline"))
    else:
        out += shape([(-30, -22), (24, -30), (32, 4), (22, 32), (-22, 34), (-34, 6)], fill, (seed, "palm"), w=3.4)
        spread = {"open": 0.28, "point": 0.12, "hold": 0.18, "splay": 0.45}[pose]
        lens = [58, 66, 62, 50]
        for k in range(4):
            ang = -math.pi / 2 - 0.55 + k * spread + (0.0 if pose != "splay" else -0.2)
            base = (-20 + k * 14, -24 - (3 if k in (1, 2) else 0))
            if pose == "point" and k > 0:
                out += finger(base, ang, lens[k] * 0.55, 16, (seed, "f", k), fill, True, 1.0)
            elif pose == "hold":
                out += finger(base, ang + 0.2, lens[k], 16, (seed, "f", k), fill, True, 0.35)
            else:
                out += finger(base, ang, lens[k], 16, (seed, "f", k), fill, True, 0.06)
            out += dot(base[0], base[1] + 10, 1.6, INK, 0.6)
        out += finger((-26, 8), math.pi + 0.7 if pose != "point" else math.pi + 0.3, 44, 19, (seed, "th"), fill, True, 0.35)
        out += ink(arc(-4, 6, 18, 14, 200, 300, 6), 1.6, (seed, "palmline"))
    if ring:
        out += shape([(-11, -20), (-1, -22), (-1, -14), (-11, -12)], GOLD, (seed, "ring"), w=1.8, breaks=1)
        out += sparkle(-6, -19, 5)
    sc = f"scale({s * flip},{s})"
    return f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({math.degrees(rot):.1f}) {sc}">{out}</g>'
