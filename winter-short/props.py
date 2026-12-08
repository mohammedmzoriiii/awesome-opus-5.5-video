"""Every noun in the script gets a visual."""
import math
from kit import *


def capsule(cx, cy, s=1.0, rot=0, a=RED, b=CREAM, seed="cap"):
    o = shape([(-40, -16), (0, -16), (0, 16), (-40, 16), (-52, 0)], a, (seed, "a"), w=3, smooth=True)
    o += shape([(0, -16), (40, -16), (52, 0), (40, 16), (0, 16)], b, (seed, "b"), w=3, smooth=True)
    o += ink([(-36, -8), (-10, -9)], 2.2, (seed, "hl"), col="#ffffff", op=0.7)
    return g(o, f"translate({cx},{cy}) rotate({rot}) scale({s})")


def pill_box(cx, cy, s=1.0, seed="abx"):
    """Antibiotic box: cobalt carton, cream label band with a capsule icon, blister sheet."""
    o = shape([(-110, -70), (110, -70), (110, 70), (-110, 70)], COBALT, (seed, "box"), w=3.8, smooth=False)
    o += shape([(110, -70), (140, -96), (140, 44), (110, 70)], COBALT_D, (seed, "side"), w=3.4, smooth=False)
    o += shape([(-110, -70), (110, -70), (140, -96), (-80, -96)], PERI, (seed, "top"), w=3.4, smooth=False)
    o += shape([(-110, -24), (110, -24), (110, 24), (-110, 24)], CREAM, (seed, "band"), w=2.6, smooth=False)
    o += capsule(-60, 0, 0.55, -20, RED, CREAM, (seed, "ic"))
    for k in range(4):
        o += ink([(-10 + k * 26, -8), (6 + k * 26, -8)], 2.0, (seed, "txt", k))
        o += ink([(-10 + k * 26, 8), (2 + k * 26, 8)], 1.6, (seed, "txt2", k))
    return g(o, f"translate({cx},{cy}) scale({s})")


def blister(cx, cy, s=1.0, rot=0, seed="bl"):
    o = shape([(-90, -50), (90, -50), (90, 50), (-90, 50)], CREAM_SH, (seed, "foil"), w=3, smooth=False)
    for i in range(4):
        for j in range(2):
            o += shape(ell(-66 + i * 44, -22 + j * 44, 16, 14, 10), "#ffffff", (seed, i, j), w=1.8, op=0.7)
            o += capsule(-66 + i * 44, -22 + j * 44, 0.3, 0, RED, CREAM, (seed, "c", i, j))
    return g(o, f"translate({cx},{cy}) rotate({rot}) scale({s})")


def virus(cx, cy, r=60, s=1.0, rot=0, seed="vir", face="smug"):
    """Cold virus: lumpy cobalt-violet blob with knobbed spikes and a cheeky face."""
    o = ""
    for k in range(12):
        a = k * math.pi / 6
        x0, y0 = math.cos(a) * r * 0.9, math.sin(a) * r * 0.9
        x1, y1 = math.cos(a) * r * 1.35, math.sin(a) * r * 1.35
        o += ink([(x0, y0), (x1, y1)], 4, (seed, "sp", k), taper=(0, 0.1))
        o += shape(ell(x1, y1, 9, 9, 8), RED, (seed, "kn", k), w=2, breaks=1)
    o += shape(ell(0, 0, r, r * 0.95, 16, 0.08, seed), PERI, seed, w=4)
    o += shape(ell(-r * 0.3, -r * 0.35, r * 0.3, r * 0.2, 10), "#a9b0e2", (seed, "hl"), outline=False)
    o += dots((0, 0, r * 0.75, r * 0.7), 14, 2.2, (seed, "d"), COBALT_D, 0.8)
    if face:
        o += eye(-r * 0.3, -r * 0.05, r * 0.16, "smug", (0.3, 0), 0.5, -1, (seed, "e1"), skin=PERI)
        o += eye(r * 0.3, -r * 0.05, r * 0.16, "smug", (0.3, 0), 0.5, 1, (seed, "e2"), skin=PERI)
        o += grin(0, r * 0.3, r * 0.6, r * 0.28, (seed, "g"), gums=False, nteeth=6)
    return g(o, f"translate({cx},{cy}) rotate({rot}) scale({s})")


def thermometer(cx, cy, s=1.0, rot=0, level=0.85, seed="th"):
    o = shape([(-12, -120), (12, -120), (12, 70), (-12, 70)], CREAM, (seed, "t"), w=3, smooth=False)
    o += shape(ell(0, 86, 22, 22, 12), RED, (seed, "bulb"), w=3)
    o += shape([(-5, 70 - 180 * level), (5, 70 - 180 * level), (5, 80), (-5, 80)], RED, (seed, "m"), outline=False, smooth=False)
    for k in range(8):
        o += ink([(12, -100 + k * 22), (4, -100 + k * 22)], 1.6, (seed, "tk", k))
    o += sparkle(-6, -90, 9)
    return g(o, f"translate({cx},{cy}) rotate({rot}) scale({s})")


def vitd_softgel(cx, cy, s=1.0, rot=0, seed="vd"):
    o = shape(ell(0, 0, 48, 30, 16, 0.02, seed), GOLD, seed, w=3.4)
    o += shape(ell(-14, -10, 16, 8, 10), "#f6d27a", (seed, "hl"), outline=False)
    o += sparkle(-18, -12, 9)
    # a tiny sun stamp
    o += shape(ell(14, 4, 10, 10, 10), RED, (seed, "sun"), w=1.6, breaks=1)
    for k in range(8):
        a = k * math.pi / 4
        o += ink([(14 + math.cos(a) * 13, 4 + math.sin(a) * 13), (14 + math.cos(a) * 19, 4 + math.sin(a) * 19)], 1.6, (seed, "r", k))
    return g(o, f"translate({cx},{cy}) rotate({rot}) scale({s})")


def moisturizer(cx, cy, s=1.0, seed="mz"):
    o = shape([(-70, -30), (70, -30), (66, 60), (-66, 60)], CREAM, (seed, "jar"), w=3.6, smooth=False)
    o += shape([(-76, -60), (76, -60), (76, -30), (-76, -30)], RED, (seed, "lid"), w=3.4, smooth=False)
    o += flower(0, 16, 20, GOLD, (seed, "fl"), RED)
    o += sparkle(-50, -50, 10)
    return g(o, f"translate({cx},{cy}) scale({s})")


def vial(cx, cy, s=1.0, rot=0, seed="vl"):
    """Blood-test tube with a red cap and a cream label."""
    o = shape([(-18, -90), (18, -90), (18, 70), (0, 90), (-18, 70)], "#e8eefa", (seed, "g"), w=3, op=0.75)
    o += shape([(-16, -10), (16, -10), (16, 70), (0, 86), (-16, 70)], RED_SH, (seed, "blood"), outline=False)
    o += shape([(-24, -130), (24, -130), (24, -88), (-24, -88)], RED, (seed, "cap"), w=3, smooth=False)
    o += shape([(-19, -60), (19, -60), (19, -24), (-19, -24)], CREAM, (seed, "lab"), w=1.8, smooth=False)
    o += ink([(-10, -48), (10, -48)], 1.6, (seed, "lt"))
    o += sparkle(-8, 30, 9)
    return g(o, f"translate({cx},{cy}) rotate({rot}) scale({s})")


def kidney(cx, cy, s=1.0, seed="kd", sad=True, happy=False):
    o = shape([(-40, -70), (20, -80), (60, -40), (50, 0), (30, 10), (56, 40), (40, 80), (-30, 80), (-60, 20), (-60, -30)], SKIN_SH, seed, w=3.6)
    o += shape(ell(-20, -30, 16, 10, 8), SKIN, (seed, "hl"), outline=False)
    if sad:
        o += eye(-24, -6, 9, "sad", (0, 0.3), 0.5, -1, (seed, "e1"), skin=SKIN_SH)
        o += eye(10, -6, 9, "sad", (0, 0.3), 0.5, 1, (seed, "e2"), skin=SKIN_SH)
        o += frown(-6, 30, 26, (seed, "f"))
    elif happy:
        o += eye(-24, -6, 9, "smug", (0, 0), 0.5, -1, (seed, "e1"), skin=SKIN_SH)
        o += eye(10, -6, 9, "smug", (0, 0), 0.5, 1, (seed, "e2"), skin=SKIN_SH)
        o += grin(-6, 26, 40, 20, (seed, "g"), gums=False, nteeth=5)
    return g(o, f"translate({cx},{cy}) scale({s})")


def co_cloud(cx, cy, s=1.0, t=0.0, seed="co"):
    """Carbon monoxide: a creeping grey-violet fume with a skull-ish face."""
    o = ""
    for k in range(5):
        x = -80 + k * 40 + 10 * math.sin(t * 2 + k)
        y = -10 * math.cos(t * 1.7 + k)
        o += shape(ell(x, y, 60, 44, 12, 0.15, (seed, k)), "#6a628f", (seed, k), w=2.4, op=0.85, breaks=1)
    o += eye(-30, -8, 11, "angry", (0, 0), 0.5, -1, (seed, "e1"), skin="#6a628f")
    o += eye(30, -8, 11, "angry", (0, 0), 0.5, 1, (seed, "e2"), skin="#6a628f")
    o += frown(0, 24, 40, (seed, "f"))
    return g(o, f"translate({cx},{cy}) scale({s})")


def tissue_box(cx, cy, s=1.0, seed="tb"):
    o = shape([(-80, -40), (80, -40), (80, 50), (-80, 50)], COBALT, (seed, "b"), w=3.4, smooth=False)
    o += flower(-40, 6, 14, CREAM, (seed, "f1")) + flower(40, 6, 14, CREAM, (seed, "f2"))
    o += shape([(-20, -40), (-30, -100), (10, -80), (30, -110), (24, -40)], "#ffffff", (seed, "t"), w=2.6)
    return g(o, f"translate({cx},{cy}) scale({s})")
