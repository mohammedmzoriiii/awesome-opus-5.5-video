"""Shot list for 'How One Man Made Himself Sick All Winter'.
Every clause gets a shot: who/what, expression, body action, camera move."""
import math
import kit
from kit import *
from props import *
import sets as S
from engine import *

SCRIPT = [
    ("S01", "It's January. He's sick, dried out, and exhausted,"),
    ("S02", "and he did it to himself."),
    ("S03", "Here are 5 common winter mistakes"),
    ("S04", "that quietly harm your health."),
    ("S05", "First: drinking less water"),
    ("S06", "because you don't feel thirsty."),
    ("S07", "Your body and kidneys still need full hydration."),
    ("S08", "Second: taking antibiotics for a cold or flu."),
    ("S09", "Most winter infections are viral."),
    ("S10", "Antibiotics won't cure them."),
    ("S11", "Third: running heaters in sealed rooms with no fresh air."),
    ("S12", "It dries your airways,"),
    ("S13", "and fuel heaters can fill the room"),
    ("S14", "with carbon monoxide."),
    ("S15", "Fourth: ignoring your Vitamin D when sunlight is scarce."),
    ("S16", "Low levels bring fatigue and weaker immunity."),
    ("S17", "Fifth: scalding hot showers with no moisturizer after."),
    ("S18", "That damages your skin barrier."),
    ("S19", "Stay healthy this winter."),
    ("S20", "Get a simple blood test"),
    ("S21", "to check your Vitamin D."),
]

WORDS, TOTAL = time_words(SCRIPT)
import json, os, re as _re
_VT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio", "voice_timing.json")
if os.path.exists(_VT):
    # hang every word on the real voiceover: each line's words spread across its clip by length
    _vt = json.load(open(_VT))
    WORDS = []
    for ln in _vt["lines"]:
        ws = ln["text"].replace("Vitamin D", "Vitamin\u00a0D").split(" ")
        wts = [len(_re.sub(r"[^A-Za-z0-9]", "", w)) + 2.2 for w in ws]
        t, span = ln["t0"], ln["t1"] - ln["t0"]
        for w, wt_ in zip(ws, wts):
            d = span * wt_ / sum(wts)
            WORDS.append((ln["id"], w, t, t + d))
            t += d
    TOTAL = _vt["total"]
CAPTIONS = chunk_captions(WORDS)
SHOT_T = {}
for sid, w, t0, t1 in WORDS:
    SHOT_T.setdefault(sid, []).append((w, t0, t1))
IDS = [s for s, _ in SCRIPT]
START = {sid: (0.0 if i == 0 else SHOT_T[sid][0][1]) for i, sid in enumerate(IDS)}
END = {sid: (START[IDS[i + 1]] if i + 1 < len(IDS) else TOTAL) for i, sid in enumerate(IDS)}


def wt(sid, k):
    """Local time (in shot) of the k-th word of shot sid."""
    k = min(k, len(SHOT_T[sid]) - 1)
    return SHOT_T[sid][k][1] - START[sid]


def dur(sid):
    return END[sid] - START[sid]


SHOTS = []


def shot(sid, set_, framing, who, expr, action, camera, cam_a, cam_b, draw, cu=False, behind=None, react=False):
    SHOTS.append(dict(id=sid, set=set_, framing=framing, who=who, expr=expr, action=action, camera=camera, cu=cu,
                      react=react, behind=behind, draw=draw,
                      cam=lambda tl, a=cam_a, b=cam_b, s=sid: cam_path(tl, dur(s), a, b)))


def tissue(s=1.0):
    return g(shape([(-26, -20), (10, -34), (30, -6), (14, 26), (-20, 22)], "#ffffff", "tissue", w=2.4) +
             ink([(-10, -10), (8, 6)], 1.4, "tissue_l"), f"scale({s})")


def puffs(t, x, y, seed, n=3, col=CREAM):
    s = ""
    for k in range(n):
        life = (t * 1.6 + k / n) % 1
        s += shape(ell(x - 30 - life * 180, y - life * 60 + k * 14, 16 + 30 * life, 12 + 22 * life, 10, 0.15, (seed, k)), col, (seed, k), w=1.8,
                   op=0.85 * (1 - life), breaks=1)
    return s


# ---------------------------------------------------------------- S01 WIDE bedroom
def d01(t):
    sid = "S01"
    sneeze = wt(sid, 5)  # "dried"
    e = seq(t, [(0, "sick"), (sneeze - 0.35, "shock"), (sneeze, "anger"), (sneeze + 0.35, "sick"), (wt(sid, 7) + 0.2, "blink"), (wt(sid, 7) + 0.35, "sick")])
    hr = spr(t, sneeze, -12, 8) if t > sneeze - 0.35 else 0
    return figure("toma", 720, 1458, 0.75, blinkify(t, e, 1), arms=(spr(t, 0.3, 10, 150), -8), poses=("hold", "open"),
                  head_rot=hr, held=(tissue(1.4), None), t=t, shiver=1.6, look=(0, 0.3))


shot("S01", "bedroom", "WIDE", "Uncle Toma by his bed, heater glowing, frost on the sealed window",
     "sick -> sneeze (shock/anger) -> sick, blinks", "shivers, lifts tissue to nose, sneezes, head snaps", "slow push-in",
     (700, 1340, 0.88), (710, 1290, 1.02), d01)


# ---------------------------------------------------------------- S02 CU Toma: did it to himself
def d02(t):
    e = seq(t, [(0, "sick"), (0.45, "blink"), (0.58, "sick"), (1.0, "smug")])  # sheepish smug at "himself"
    hr = spr(t, 1.0, 0, -10) if t > 1.0 else lerp(0, 6, ease(t / 0.9))
    return figure("toma", 700, 1458, 0.75, e, arms=(8, -8), head_rot=hr, head_dy=lerp(0, 10, ease(t)), t=t, look=(0.2, 0.5))


shot("S02", "bedroom", "CU", "Toma's face, room out of focus", "sick -> blink -> sheepish smug",
     "head sinks in shame, then a guilty chin-up", "drift in", (705, 1250, 2.3), (700, 1245, 2.6), d02, cu=True)


# ---------------------------------------------------------------- S03 INSERT count to five
def d03(t):
    sid = "S03"
    n = 1
    for k, wk in enumerate([2, 2, 3, 4, 5]):
        if t >= wt(sid, 2) + k * 0.18:
            n = k + 1
    pop = spr(t, wt(sid, 2) + (n - 1) * 0.18, 1.15, 1.0)
    return hand(700, 1240, 3.0 * pop, -0.1, True, True, f"count{n}", "count_hand")


shot("S03", "bedroom", "INSERT", "Toma's ringed hand, fingers popping up one by one: 1-2-3-4-5",
     "-", "each finger snaps up on a spring", "punch-in on each finger", (700, 1200, 1.4), (700, 1200, 1.6), d03, cu=True)


# ---------------------------------------------------------------- S04 REACTION Rose scolds
def d04(t):
    e = seq(t, [(0, "anger"), (0.55, "blink"), (0.65, "anger"), (1.0, "shock")])
    wag = -150 + 14 * math.sin(t * 16)
    s = figure("toma", 380, 1458, 0.75, blinkify(t, "sick", 2), arms=(10, -10), t=t, look=(1, 0), shiver=1.2)
    s += figure("rose", 1020, 1617, 0.85, e, arms=(spr(t, 0.1, 6, 40), spr(t, 0.0, -10, wag)), poses=("open", "point"),
                head_rot=-6 + 3 * math.sin(t * 8), t=t, look=(-1, 0))
    return s


shot("S04", "bedroom", "REACTION", "Nana Rose storms in, Toma shrinks at left", "anger -> shock",
     "Rose wags her finger, chest heaving; Toma cowers", "orbit right, push", (900, 1350, 1.05), (980, 1330, 1.2), d04, react=True)


# ---------------------------------------------------------------- S05 WIDE kitchen: refuses water
def d05(t):
    sid = "S05"
    refuse = wt(sid, 2)
    s = figure("toma", 430, 1500, 0.8, seq(t, [(0, "neutral"), (refuse, "smug")]),
               arms=(8, spr(t, refuse, -8, -105)), poses=("open", "splay"), head_rot=spr(t, refuse, 0, 9), t=t, look=(1, 0))
    s += figure("rose", 980, 1600, 0.95, blinkify(t, "neutral", 3) if t < refuse else "anger",
                arms=(spr(t, 0.2, 10, 100), -8), poses=("hold", "open"), held=(S.glass(0, 40, 0.85, 1.1), None), t=t, look=(-1, 0))
    return s


shot("S05", "kitchen", "WIDE", "Rose offers a full glass of water; Toma at the counter", "neutral -> smug; Rose -> anger",
     "Rose holds the glass out, Toma throws up a 'no' palm", "drift right", (680, 1320, 0.9), (720, 1290, 1.0), d05, react=True)


# ---------------------------------------------------------------- S06 CU Toma smug: not thirsty
def d06(t):
    e = seq(t, [(0, "smug"), (0.5, "blink"), (0.6, "smug"), (1.05, "neutral"), (1.2, "smug")])
    chuckle = 4 * abs(math.sin(t * 12)) if 0.3 < t < 1.0 else 0
    return figure("toma", 430, 1500, 0.8, e, arms=(8, -105), poses=("open", "splay"), head_rot=10, head_dy=-chuckle, t=t, look=(0.5, -0.4))


shot("S06", "kitchen", "CU", "Toma, chin up", "smug -> blink -> smug", "head cocked, silent chuckle (shoulders bob)",
     "push-in", (440, 1300, 2.3), (435, 1270, 2.6), d06, cu=True)


# ---------------------------------------------------------------- S07 INSERT kidney + water
def d07(t):
    sid = "S07"
    pour = wt(sid, 6)
    happy = t > pour + 0.25
    sq = spr(t, pour + 0.25, 0.85, 1.0) if happy else 0.9 + 0.02 * math.sin(t * 3)
    s = g(kidney(0, 0, 1.0, "kid", sad=not happy, happy=happy), f"translate(700,1300) scale({3.0 * sq:.3f},{3.0 / sq ** 0.3:.3f})")
    tilt = spr(t, pour - 0.2, 0, -70) if t > pour - 0.2 else 0
    gx, gy = 980 - 40 * ease((t - pour + 0.3) * 3), 900
    if t > pour:
        k = min(1, (t - pour) * 4)
        s += shape([(gx - 90, gy - 20), (gx - 60, gy - 30), (lerp(gx - 60, 760, k), lerp(gy, 1180, k)), (lerp(gx - 100, 720, k), lerp(gy, 1180, k))],
                   "#9fb4e6", "stream", w=2.0, op=0.85)
        R = rng("drops")
        for i in range(8):
            s += dot(720 + R.uniform(-90, 90), 1180 + ((t * 300 + i * 40) % 160) - 80, 5, "#9fb4e6", 0.9)
    s += g(S.glass(0, 0, 0.8 - 0.4 * ease((t - pour) * 2), 1.0), f"translate({gx},{gy}) rotate({tilt:.1f}) scale(2.2)")
    return s


shot("S07", "kitchen", "INSERT", "A sad, wrinkled kidney; a glass tips and pours water on it", "kidney sad -> happy",
     "kidney droops, squashes and springs up when the water lands", "tilt down with the pour",
     (720, 1080, 1.45), (710, 1200, 1.6), d07, cu=True)


# ---------------------------------------------------------------- S08 WIDE pharmacy: demands antibiotics
def pell_behind(expr, arms=(8, -8), poses=("open", "open"), held=(None, None), x=960, look=(0, 0), hr=0.0):
    return lambda t: figure("pell", x, 1100, 0.8, blinkify(t, expr(t) if callable(expr) else expr, 4), arms=arms, poses=poses,
                            held=held, t=t, look=look, head_rot=hr)


def d08(t):
    sid = "S08"
    slam = wt(sid, 2)
    e = seq(t, [(0, "neutral"), (slam, "anger"), (slam + 0.5, "blink"), (slam + 0.6, "anger")])
    return figure("toma", 400, 1522, 0.8, e, arms=(10, spr(t, slam, -30, -95) if t < slam + 0.25 else spr(t, slam + 0.25, -95, -55)),
                  poses=("open", "fist"), head_rot=spr(t, slam, 0, 8), t=t, look=(1, -0.3))


def b08(t):
    e = "smug" if t > wt("S08", 6) else "neutral"
    return pell_behind(e, arms=(spr(t, 0.4, 8, 130), -8), poses=("hold", "open"), held=(pill_box(0, -60, 0.7), None), look=(-1, 0))(t)


shot("S08", "pharmacy", "WIDE", "Toma at the counter, Dr. Pell behind it with an antibiotic box", "Toma neutral -> anger; Pell skeptical smug",
     "Toma bangs his fist on the counter; Pell lifts the box out of reach", "slow push",
     (700, 1260, 0.9), (690, 1240, 1.0), lambda t: d08(t), behind=b08, react=True)


# ---------------------------------------------------------------- S09 CU Pell: infections are viral
def d09(t):
    e = seq(t, [(0, "smug"), (0.6, "blink"), (0.7, "smug"), (1.1, "neutral")])
    s = figure("pell", 960, 1100, 0.8, e, arms=(spr(t, 0.15, 10, 158), -8), poses=("point", "open"), t=t, look=(-0.6, -0.3), head_rot=4)
    s += virus(1150 + 20 * math.sin(t * 3), 820 + 15 * math.cos(t * 4), 60, 1.0, 10 * math.sin(t * 2), "v09")
    return s


shot("S09", "pharmacy", "CU", "Dr. Pell, finger up; a grinning cold virus floats by his ear", "smug -> blink -> neutral",
     "lecturing finger snaps up, head tilts", "drift left", (980, 930, 2.0), (960, 915, 2.25), d09, cu=True)


# ---------------------------------------------------------------- S10 INSERT capsule bounces off virus
def d10(t):
    hit = 0.45
    sq = spr(t, hit, 0.78, 1.0) if t > hit else 1.0
    s = g(virus(0, 0, 70, 1.0, 6 * math.sin(t * 5), "v10"), f"translate(760,1200) scale({2.4 * sq:.3f},{2.4 / sq:.3f})")
    if t < hit:
        k = t / hit
        s += capsule(lerp(250, 560, k), lerp(1400, 1220, k), 2.0, 30)
    else:
        k = t - hit
        s += capsule(560 - 500 * k, 1220 - 900 * k + 1400 * k * k, 2.0, 30 + 900 * k)
        s += sparkle(600, 1200, 40 * max(0, 1 - k * 4))
    return s


shot("S10", "pharmacy", "INSERT", "A giant smug virus; an antibiotic capsule flies in and bounces off", "virus smug",
     "capsule hits, virus squashes and springs back, capsule spins away", "punch-in on impact",
     (740, 1220, 1.35), (760, 1210, 1.6), d10, cu=True)


# ---------------------------------------------------------------- S11 WIDE bedroom: heater up, window sealed
def d11(t):
    sid = "S11"
    e = seq(t, [(0, "neutral"), (wt(sid, 3), "smug")])
    a0 = spr(t, wt(sid, 3), 8, 95)          # shoves window shut
    a1 = spr(t, wt(sid, 1), -8, -40)        # points at heater
    return figure("toma", 800, 1458, 0.75, blinkify(t, e, 5), arms=(a0, a1), poses=("splay", "point"),
                  head_rot=spr(t, wt(sid, 3), 0, -6), t=t, look=(-1 if t > wt(sid, 3) else 1, 0))


def ff11(t):
    return ""


shot("S11", "bedroom", "WIDE", "Toma between the sealed window and the roaring heater", "neutral -> smug",
     "points at the heater, then shoves the window frame shut", "push-in, slight orbit",
     (720, 1330, 0.9), (780, 1310, 1.02), d11)


# ---------------------------------------------------------------- S12 CU Toma coughing
def d12(t):
    coughs = [0.1, 0.45]
    e = "sick"
    dy = 0
    for c in coughs:
        if c <= t < c + 0.22:
            e = "anger"
        if t >= c:
            dy = spr(t, c, 18, 0)
    s = figure("toma", 800, 1458, 0.75, blinkify(t, e, 6), arms=(10, -10), head_dy=dy, head_rot=-dy * 0.3, t=t, look=(0, 0.4))
    for c in coughs:
        if t > c:
            s += puffs(t - c, 790, 1340, ("cough", c), 3)
    return s


shot("S12", "bedroom", "CU", "Toma's face, room out of focus", "sick -> cough (open mouth) -> sick",
     "two dry coughs jerk his head; dusty puffs fly", "drift in", (800, 1260, 2.3), (790, 1250, 2.55), d12, cu=True)


# ---------------------------------------------------------------- S13 INSERT heater + carbon monoxide
def d13(t):
    k = ease(t / 1.4)
    return co_cloud(1060 - 40 * k, 1420 - 260 * k, 0.6 + 0.9 * k, t, "co13")


shot("S13", "bedroom", "INSERT", "The kerosene heater; a grey carbon monoxide cloud with an angry face creeps up out of it", "cloud angry",
     "cloud swells and rises, wobbling", "tilt up with the cloud", (1060, 1520, 1.7), (1040, 1380, 1.85), d13)


# ---------------------------------------------------------------- S14 REACTION Rose bursts in
def d14(t):
    s = figure("toma", 560, 1458, 0.75, seq(t, [(0, "sick"), (0.3, "blink"), (0.45, "sick")]), arms=(10, -10), t=t, lean=-3 * math.sin(t * 3), look=(0.5, 0.2))
    s += co_cloud(820, 1000, 1.3, t, "co14")
    s += figure("rose", 1080, 1617, 0.85, "shock", arms=(spr(t, 0.05, 10, 150), spr(t, 0.05, -10, -150)),
                poses=("splay", "splay"), head_rot=spr(t, 0.05, 0, -10), head_dy=spr(t, 0.05, 0, -14), t=t, look=(-1, -0.5))
    return s


shot("S14", "bedroom", "REACTION", "Rose bursts in, sees the cloud; Toma sways dizzily behind", "Rose shock; Toma sick",
     "Rose recoils, arms fly up; Toma wobbles", "punch-in on Rose", (900, 1320, 1.0), (960, 1300, 1.2), d14, react=True)


# ---------------------------------------------------------------- S15 WIDE street: no sunlight
def d15(t):
    x = 380 + 230 * t / max(dur("S15"), 0.1)
    step = abs(math.sin(t * 5))
    return figure("toma", x, 1480 - 10 * step, 0.8, blinkify(t, "sick", 7), arms=(8 + 10 * math.sin(t * 5), -8 + 10 * math.sin(t * 5)),
                  lean=4, head_rot=8, head_dy=10, t=t, look=(0.4, 0.5), shiver=1.0)


shot("S15", "street", "WIDE", "Snowy street, the pale winter sun hiding behind cloud; Toma trudges hunched", "sick, blinks",
     "slow hunched walk, arms swinging, shivering", "pan with him", (520, 1320, 0.92), (720, 1300, 1.0), d15)


# ---------------------------------------------------------------- S16 CU Toma fatigue + immunity
def d16(t):
    sid = "S16"
    droop = ease(t / 0.9) * 14
    jolt = spr(t, wt(sid, 3), 14, 0) if t > wt(sid, 3) else droop
    e = seq(t, [(0, "sick"), (0.35, "blink"), (0.75, "sick"), (wt(sid, 3), "shock"), (wt(sid, 3) + 0.35, "sick"), (wt(sid, 6), "blink"), (wt(sid, 6) + 0.12, "sick")])
    s = figure("toma", 700, 1480, 0.8, e, arms=(8, -8), head_dy=jolt, head_rot=jolt * 0.4, t=t, look=(0.6, 0))
    fade = max(0.2, 1 - t / 1.2)
    s += g(vitd_softgel(0, 0, 1.0, 20 * math.sin(t * 3), "vd16"), f"translate(930,{1050 + 160 * (1 - fade):.1f}) scale({1.6 * fade:.2f})")
    if t > wt(sid, 5):
        s += virus(500, 1000 + 30 * math.sin(t * 6), 50, spr(t, wt(sid, 5), 0.2, 1.0), 0, "v16")
    return s


shot("S16", "street", "CU", "Toma's tired face; a vitamin D capsule shrinks away, a virus pops up", "sick -> blink (nodding off) -> shock jolt -> sick",
     "head sags, jolts awake", "drift", (700, 1220, 2.05), (705, 1200, 2.3), d16, cu=True)


# ---------------------------------------------------------------- S17 WIDE bathroom: hot shower, no moisturizer
def d17(t):
    sid = "S17"
    swat = wt(sid, 5)
    jar_x = 950 + (spr(t, swat, 0, 150) if t > swat else 0)
    s = g(moisturizer(0, 0), f"translate({jar_x:.1f},1290) rotate({min(80, max(0, (t - swat) * 300)) if t > swat else 0:.1f})")
    s += figure("rose", 640, 1600, 0.95, blinkify(t, seq(t, [(0, "smug"), (swat, "anger"), (swat + 0.35, "smug")]), 8),
                arms=(spr(t, 0.2, 10, 150) + 15 * math.sin(t * 10) if t < swat else 150, spr(t, swat, -10, -80)), poses=("open", "splay"),
                head_rot=-8, t=t, look=(1 if t > swat - 0.2 else 0, 0))
    return s


shot("S17", "bathroom", "WIDE", "Rose in her towel turban fresh from a scalding shower, steam everywhere", "smug -> anger (swat) -> smug",
     "fans herself, then swats the moisturizer jar off the tub", "push-in", (660, 1400, 0.92), (700, 1380, 1.05), d17)


# ---------------------------------------------------------------- S18 CU Rose: cracked skin
def d18(t):
    e = seq(t, [(0, "neutral"), (0.25, "shock")])
    s = figure("rose", 640, 1600, 0.95, e, arms=(10, -10), head_rot=spr(t, 0.25, 0, -8), head_dy=spr(t, 0.25, 0, -10), t=t, look=(1, 0.4))
    up = spr(t, 0.2, 140, 0)
    hs = hand(820, 1430 + up, 1.6, -0.3, True, True, "splay", "rose_dry")
    cr = crack(790, 1440 + up, 70, 0.3, "rc1", 2, 1.8) + crack(840, 1420 + up, 50, 2.2, "rc2", 1, 1.6)
    R = rng("flakes")
    fl = "".join(dot(780 + R.uniform(-60, 60), 1500 + up + ((t * 120 + i * 30) % 200), 3, CREAM, 0.9) for i in range(10))
    return s + hs + g(cr) + fl


shot("S18", "bathroom", "CU", "Rose's face and her raised hand, skin cracked and flaking", "neutral -> shock",
     "hand flies up into view, she recoils from it", "punch-in", (700, 1440, 2.0), (710, 1430, 2.3), d18, cu=True)


# ---------------------------------------------------------------- S19 WIDE pharmacy: stay healthy
def d19(t):
    s = figure("toma", 330, 1522, 0.8, blinkify(t, "smug", 9), arms=(spr(t, 0.1, 8, 150) + 12 * math.sin(t * 9), -8), poses=("splay", "open"), t=t, look=(1, 0))
    s += figure("rose", 1090, 1673, 0.95, blinkify(t, "smug", 10), arms=(10, spr(t, 0.2, -10, -150) + 12 * math.sin(t * 9 + 1)), poses=("open", "splay"), t=t, look=(-1, 0))
    return s


shot("S19", "pharmacy", "WIDE", "All three at the pharmacy, waving", "everyone smug/joy",
     "Toma and Rose wave, Pell nods", "pull back slightly", (700, 1240, 1.02), (700, 1250, 0.9), d19,
     behind=pell_behind("smug", arms=(spr(0.5, 0, 8, 40), -8)), react=True)


# ---------------------------------------------------------------- S20 INSERT blood test vial
def d20(t):
    s = head_only("pell", 1010, 1020, 1.3, seq(t, [(0, "smug"), (0.6, "blink"), (0.72, "smug")]), rot=-8, look=(-1, 0.2), t=t)
    up = spr(t, 0.05, 220, 0)
    s += g(vial(0, -90, 1.0, 0) + hand(0, 40, 1.0, 0, True, False, "hold", "vial_hand"), f"translate(620,{1200 + up:.1f}) scale(2.4) rotate({-8 + 3 * math.sin(t * 4):.1f})")
    s += sparkle(600, 980 + up, 30 * (0.6 + 0.4 * math.sin(t * 10)))
    return s


shot("S20", "pharmacy", "INSERT", "Dr. Pell's hand holds up a blood-test tube; his smug face leans in at right", "Pell smug -> blink",
     "tube springs up into frame and glints", "punch-in", (760, 1120, 1.4), (760, 1110, 1.6), d20, cu=True, react=True)


# ---------------------------------------------------------------- S21 CU Toma grin + vitamin D
def d21(t):
    e = seq(t, [(0, "neutral"), (0.2, "smug"), (0.9, "blink"), (1.0, "smug")])
    s = figure("toma", 700, 1480, 0.8, e, arms=(spr(t, 0.15, 8, 165), -8), poses=("fist", "open"), head_rot=-6, t=t, look=(-0.6, -0.2),
               held=(g(vitd_softgel(0, 0, 1.0, -20, "vd21"), "translate(10,-95) scale(1.7)"), None))
    s += sparkle(684, 1342, 22 * abs(math.sin(t * 6)))
    return s


shot("S21", "pharmacy", "CU", "Toma, beaming, holds up a vitamin D capsule; gold tooth glints", "neutral -> smug grin",
     "arm shoots up with the capsule, chin up", "push-in to finish", (630, 1260, 1.45), (640, 1240, 1.65), d21, cu=True)


# ---------------------------------------------------------------- wire 'behind' layers into the bg
def finalize():
    for s in SHOTS:
        s["t0"], s["t1"] = START[s["id"]], END[s["id"]]
        if s.get("behind"):
            b = s["behind"]
            d = s["draw"]
            s["draw_behind"] = b
    return SHOTS


finalize()
