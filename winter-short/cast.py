"""Original cast for 'How One Man Made Himself Sick All Winter'.

UNCLE TOMA  - lead. Huge, jowly, cobalt knit beanie with gold pompom, black barbed moustache.
DR. PELL    - pharmacist. Thin, tall, enormous long nose, round gold spectacles, pencil moustache.
NANA ROSE   - short, round, cream towel turban with red stripes, gold tooth, gold hoops.
Each head is drawn in local coords with the face centre at (0,0).
"""
import math
from kit import *

EXPRS = ["neutral", "blink", "anger", "smug", "shock", "sick"]


# ======================================================================= UNCLE TOMA
def toma_head(expr="neutral", look=(0, 0)):
    drop = {"shock": 60, "anger": 34}.get(expr, 0)
    jw = jaw_warp(95, 175, drop, 0, 0.04 if drop else 0)
    s = ""
    # double chin / neck behind
    with warp(jw):
        s += shape([(-120, 200), (-70, 285), (0, 300), (70, 285), (120, 200), (0, 240)], SKIN_SH, "t_neck", w=3.6)
        s += ink(arc(0, 262, 70, 26, 20, 160, 9), 2.4, "t_chin2")
    # ears
    s += shape(ell(-172, 20, 26, 40, 12, 0.06, "t_el"), SKIN, "t_el", w=3.4)
    s += ink(arc(-170, 22, 12, 22, 120, 260, 6), 1.8, "t_el_in")
    s += shape(ell(172, 20, 26, 40, 12, 0.06, "t_er"), SKIN_SH, "t_er", w=3.4)
    s += ink(arc(170, 22, 12, 22, -80, 60, 6), 1.8, "t_er_in")
    # head mass: pear, jowls hanging wider than the brow
    head = [(-125, -150), (-155, -70), (-168, 30), (-182, 120), (-168, 190), (-118, 240), (-45, 262), (45, 262),
            (118, 240), (168, 190), (182, 120), (168, 30), (155, -70), (125, -150), (0, -172)]
    with warp(jw):
        s += shape(head, SKIN, "t_head", w=4.4, breaks=3)
        # shade: right side of jowl (light from left) + under beanie
        s += shape([(150, -40), (166, 40), (178, 120), (165, 185), (120, 232), (128, 160), (138, 80)], SKIN_SH, "t_jsh", outline=False)
        s += shape([(-160, -84), (160, -76), (155, -52), (0, -58), (-156, -56)], SKIN_SH, "t_capsh", outline=False)
        # light: fat of the cheeks catching light
        s += shape(ell(-92, 62, 34, 22, 10, 0.08, "t_chl", -0.3), SKIN_LT, "t_chl", outline=False)
        s += shape(ell(86, 66, 24, 15, 10, 0.08, "t_chr", 0.3), SKIN_LT, "t_chr", outline=False)
        # nose-to-jowl folds, deep
        s += ink([(-42, 55), (-72, 105), (-92, 160), (-98, 205)], 3.4, "t_fold_l", taper=(0.1, 0.5))
        s += ink([(42, 55), (72, 105), (92, 160), (98, 205)], 3.4, "t_fold_r", taper=(0.1, 0.5))
        # jowl wrinkles following the skull
        s += ink(arc(-135, 175, 34, 50, 40, 120, 6), 2.0, "t_jw_l")
        s += ink(arc(135, 175, 34, 50, 60, 140, 6), 2.0, "t_jw_r")
        # stubble bristles on jowls and chin
        s += ticks((-110, 190, 38, 30), 26, 5, 1.2, "t_stb_l", w=1.5)
        s += ticks((110, 190, 38, 30), 26, 5, 1.9, "t_stb_r", w=1.5)
        s += ticks((0, 232, 58, 18), 26, 4.5, 1.57, "t_stb_c", w=1.5)
        s += dots((-120, 120, 30, 30), 10, 1.1, "t_pores_l", FINE, 0.6)
        s += dots((120, 120, 30, 30), 10, 1.1, "t_pores_r", FINE, 0.6)
    # forehead wrinkles (short, follow the skull)
    for k in range(2):
        s += ink(arc(0, -10 + k * 0, 70 - k * 14, 46 - k * 6, 235, 305, 7), 1.9, ("t_fw", k)) if False else ""
    # eyes: small, crowded to the middle
    estate = {"neutral": "open", "blink": "closed", "anger": "angry", "smug": "smug", "shock": "shock", "sick": "sad"}[expr]
    for side, x in ((-1, -46), (1, 46)):
        s += eye(x, -4, 18, estate, look, 0.5, side, ("t_eye", side))
        if estate not in ("shock",):
            s += bags(x, -4, 17, 3 if expr == "sick" else 2, ("t_bag", side))
    # nose: bulbous, red-tipped by the cold
    ncol = SKIN_SH if expr == "sick" else SKIN
    s += shape([(-10, -8), (10, -8), (24, 22), (46, 40), (40, 66), (0, 76), (-40, 66), (-46, 40), (-24, 22)], ncol, "t_nose", w=3.8)
    s += shape(ell(-14, 40, 13, 9, 10, 0.05, "t_nhl", -0.4), SKIN_LT, "t_nhl", outline=False)
    nr = 6 if expr == "anger" else 4
    s += shape(ell(-18, 62, nr + 2, nr, 8), MOUTH, "t_nos_l", outline=False)
    s += shape(ell(18, 62, nr + 2, nr, 8), MOUTH, "t_nos_r", outline=False)
    if expr == "anger":
        s += ink(arc(-40, 52, 10, 16, 110, 250, 6), 2.2, "t_flare_l") + ink(arc(40, 52, 10, 16, -70, 70, 6), 2.2, "t_flare_r")
    if expr == "sick":
        s += shape([(-6, 78), (6, 78), (4, 96), (0, 100), (-4, 96)], "#bfe0f0", "t_drip", w=1.6, breaks=1)
    # mouth (top edge fixed under the moustache, jaw carries the bottom)
    if expr == "shock":
        s += open_mouth(0, 100 + (32 + drop) / 2 - 6, 74, 32 + drop, "t_mo", shape_="o")
    elif expr == "anger":
        s += open_mouth(0, 100 + (26 + drop) / 2 - 6, 96, 26 + drop, "t_ma", shape_="rect", nteeth=8)
    elif expr == "smug":
        s += grin(0, 106, 118, 46, "t_grin", gold=2)
    elif expr == "sick":
        s += frown(0, 118, 56, "t_frown", 1.3)
    else:
        s += ink([(-34, 114), (0, 118), (34, 113)], 3.6, "t_mouth_n")
    # chin dimple line under lip
    with warp(jw):
        s += ink(arc(0, 150, 22, 8, 20, 160, 5), 2.0, "t_lip_lo")
    # moustache: solid black, barbed lower edge, lifts with a grin
    lift = -10 if expr == "smug" else (-4 if expr in ("shock", "anger") else 0)
    must = [(-6, 76), (-40, 74 + lift), (-78, 86 + lift), (-96, 104 + lift)]
    R = rng("t_must")
    lower = []
    for k in range(9):
        x = -96 + k * 12
        lower.append((x, 104 + lift + (7 if k % 2 else 0) + R.uniform(-2, 2) - (6 if abs(x) < 12 else 0)))
    lower = [(x, y) for x, y in lower]
    mpts = must + lower[1:] + [(96, 104 + lift), (78, 86 + lift), (40, 74 + lift), (6, 76), (0, 82)]
    s += shape(mpts, INK, "t_must", w=2.4, jit=0.8)
    s += ink([(-60, 82 + lift), (-80, 96 + lift)], 1.4, "t_must_hl", col="#4a2a22") + ink([(50, 82 + lift), (74, 94 + lift)], 1.4, "t_must_hr", col="#4a2a22")
    # brows
    bb = {"neutral": (0, -40, 0), "blink": (0, -40, 0), "anger": (14, -28, 0), "smug": (-4, -46, 4),
          "shock": (-2, -66, 10), "sick": (-10, -40, 0)}[expr]
    s += brow(-48, bb[1], 52, -bb[0], ("t_brow", -1), 7, arch=bb[2])
    s += brow(48, bb[1] + (-6 if expr == "smug" else 0), 52, bb[0], ("t_brow", 1), 7, arch=bb[2])
    if expr == "anger":
        s += ink([(-8, -30), (-4, -14)], 2.0, "t_furrow1") + ink([(8, -30), (4, -14)], 2.0, "t_furrow2")
    if expr == "shock":
        for k in range(3):
            s += ink(arc(0, -50, 56 - k * 10, 14, 200, 340, 7), 1.7, ("t_fw", k))
    # beanie: cobalt knit, ribbed cuff, gold pompom
    cap = ""
    cap += shape([(-160, -70), (-158, -150), (-110, -228), (0, -258), (110, -228), (158, -150), (160, -70)], COBALT, "t_cap", w=4.2)
    cap += shape([(60, -238), (130, -200), (158, -140), (160, -86), (120, -86), (110, -170)], COBALT_D, "t_cap_sh", outline=False)
    cap += knit(-140, -230, 140, -100, 6, "t_capknit", col=CREAM, step=14)
    cap += shape([(-172, -100), (172, -98), (176, -52), (0, -48), (-176, -54)], COBALT, "t_cuff", w=4.0)
    for k in range(17):
        x = -162 + k * 20
        cap += ink([(x, -94), (x + 1, -58)], 1.9, ("t_rib", k), col=COBALT_D if k % 2 else INK)
    cap += shape(ell(8, -270, 40, 36, 14, 0.12, "t_pom"), GOLD, "t_pom", w=3.0)
    cap += fur(ell(8, -270, 40, 36, 14, 0.12, "t_pom") + [ell(8, -270, 40, 36, 14, 0.12, "t_pom")[0]], "t_pomfur", 7)
    cap += ticks((8, -270, 26, 22), 14, 5, 0.9, "t_pomt", w=1.6)
    s += g(cap, "translate(0,-18)")
    return s


def toma_body(flavor="stand"):
    """Huge round torso in a red knit sweater, gold scarf with fringes. Neck pivot at (0,0)."""
    s = ""
    torso = [(-200, 10), (-262, 110), (-290, 300), (-270, 470), (-180, 560), (0, 590), (180, 560), (270, 470), (290, 300), (262, 110), (200, 10)]
    s += shape(torso, RED, "tb_torso", w=4.6, breaks=3)
    s += shape([(120, 60), (240, 150), (282, 300), (262, 460), (180, 548), (200, 380)], RED_SH, "tb_sh", outline=False)
    # knit rows + cable pattern
    for r in range(9):
        y = 120 + r * 48
        half = 230 if r > 1 else 190
        s += dash_row((-half, y), (half, y + 6), step=13, L=7, seed=("tb_k", r), col=CREAM)
    s += medallion(-120, 330, 26, "tb_med1")
    s += medallion(120, 330, 26, "tb_med2")
    # belly folds
    s += ink(arc(0, 470, 150, 40, 20, 160, 9), 2.4, "tb_belly")
    # scarf
    s += shape([(-180, -10), (-100, -40), (0, -44), (100, -40), (180, -10), (170, 60), (0, 80), (-170, 60)], GOLD, "tb_scarf", w=4.0)
    s += shape([(40, 40), (110, 50), (120, 260), (60, 250)], GOLD, "tb_tail", w=3.6)
    s += shape([(84, 50), (112, 52), (120, 255), (96, 252)], GOLD_SH, "tb_tail_sh", outline=False)
    for k in range(4):
        y = 80 + k * 46
        s += ink([(58, y), (118, y + 4)], 3.2, ("tb_stripe", k), col=RED)
    for k in range(7):
        x = 62 + k * 9
        s += ink([(x, 252), (x + 2, 290)], 2.2, ("tb_fringe", k))
    for r in range(2):
        s += dash_row((-160, 4 + r * 26), (160, 4 + r * 26), step=12, L=6, seed=("tb_sk", r), col=GOLD_SH)
    # legs / slippers
    s += shape([(-150, 560), (-160, 700), (-40, 700), (-30, 585)], COBALT, "tb_legl", w=4.0)
    s += shape([(30, 585), (40, 700), (160, 700), (150, 560)], COBALT_D, "tb_legr", w=4.0)
    s += shape(ell(-110, 712, 70, 22, 12, 0.05, "tb_shoe_l"), CREAM, "tb_shoe_l", w=3.6)
    s += shape(ell(110, 712, 70, 22, 12, 0.05, "tb_shoe_r"), CREAM_SH, "tb_shoe_r", w=3.6)
    s += dash_row((-170, 700), (-50, 700), step=9, L=5, seed="tb_slip", col=INK)
    return s


def toma_arm(side=1, ang=0.0, lit=True, pose="open", ring=True):
    """Arm hanging from shoulder pivot (0,0). ang rotates the whole arm."""
    col = RED if lit else RED_SH
    s = shape([(-40, -10), (40, -14), (50, 120), (46, 230), (-30, 236), (-46, 120)], col, ("ta", side), w=4.2)
    s += shape([(-36, 222), (40, 218), (44, 250), (-36, 256)], CREAM, ("ta_cuff", side), w=3.2)
    for k in range(5):
        s += ink([(-30 + k * 16, 226), (-29 + k * 16, 250)], 1.6, ("ta_rib", side, k))
    for r in range(4):
        s += dash_row((-36, 40 + r * 45), (40, 40 + r * 45), step=13, L=6, seed=("ta_k", side, r), col=CREAM)
    s += hand(4, 286, 1.15, math.pi if pose in ("open","fist") else 0, lit, ring, pose, ("th", side, pose), flip=side)
    return f'<g transform="rotate({ang:.1f})">{s}</g>'


# ======================================================================= DR. PELL
def pell_head(expr="neutral", look=(0, 0)):
    drop = {"shock": 54, "anger": 26}.get(expr, 0)
    jw = jaw_warp(90, 150, drop)
    s = ""
    # long thin neck + collar
    s += shape([(-30, 150), (-34, 250), (34, 250), (30, 150)], SKIN_SH, "p_neck", w=3.4)
    s += ink([(-10, 200), (-4, 240)], 1.8, "p_adam")
    # tall narrow egg head, hollow cheeks
    head = [(-70, -190), (-104, -110), (-112, -10), (-104, 70), (-80, 150), (-40, 190), (20, 196), (70, 160), (100, 80), (112, -10), (104, -110), (70, -190), (0, -214)]
    s += shape(ell(-112, -10, 16, 30, 10, 0.06, "p_el"), SKIN, "p_el", w=3.2)
    s += shape(ell(112, -10, 16, 30, 10, 0.06, "p_er"), SKIN_SH, "p_er", w=3.2)
    with warp(jw):
        s += shape(head, SKIN, "p_head", w=4.2, breaks=3)
        s += shape([(70, -150), (104, -80), (108, 20), (96, 100), (60, 160), (78, 60), (82, -40)], SKIN_SH, "p_sh", outline=False)
        # gaunt cheek hollows
        s += ink([(-78, 40), (-70, 90), (-52, 130)], 2.6, "p_hollow_l")
        s += ink([(78, 40), (70, 90), (52, 130)], 2.6, "p_hollow_r")
        s += shape(ell(-66, -2, 18, 10, 8), SKIN_LT, "p_cb", outline=False)
        s += ticks((0, 168, 44, 14), 16, 4, 1.57, "p_stb", w=1.4)
    # forehead wrinkles that follow the skull
    for k in range(3):
        s += ink(arc(0, -60, 62 - k * 8, 40, 240 + k * 3, 300 - k * 3, 7), 1.7, ("p_fw", k))
    # slick black hair, side part, barbed edge
    hair = [(-108, -100), (-100, -170), (-60, -218), (10, -228), (80, -205), (108, -140), (110, -96), (90, -150), (40, -176), (-10, -170), (-34, -150), (-60, -164), (-86, -130)]
    s += shape(hair, INK, "p_hair", w=2.4)
    for k in range(6):
        s += ink([(-50 + k * 22, -200), (-30 + k * 22, -176)], 1.2, ("p_hairhl", k), col="#4a2a22")
    # eyes behind round gold spectacles
    estate = {"neutral": "open", "blink": "closed", "anger": "angry", "smug": "smug", "shock": "shock", "sick": "sad"}[expr]
    for side, x in ((-1, -36), (1, 36)):
        s += eye(x, -20, 12, estate, look, 0.42, side, ("p_eye", side))
        if estate != "shock":
            s += bags(x, -20, 12, 1, ("p_bag", side))
        s += ink(arc(x, -20, 27, 25, 0, 360, 16), 3.0, ("p_spec", side), col=GOLD_SH)
        s += ink(arc(x, -20, 25, 23, 200, 250, 5), 2.0, ("p_spec_hl", side), col="#fff1c8", op=0.9)
    s += ink([(-10, -22), (0, -26), (10, -22)], 2.6, "p_bridge", col=GOLD_SH)
    s += sparkle(-48, -34, 7)
    # enormous long nose, drooping to the right
    s += shape([(-8, -20), (8, -22), (30, 40), (62, 92), (66, 112), (44, 118), (10, 104), (-14, 96), (-18, 70)], SKIN, "p_nose", w=3.8)
    s += shape([(26, 40), (56, 90), (62, 108), (44, 112)], SKIN_SH, "p_nose_sh", outline=False)
    s += shape(ell(4, 30, 6, 16, 8, 0.05, "p_nhl", -0.4), SKIN_LT, "p_nhl", outline=False)
    nr = 5 if expr == "anger" else 3.5
    s += shape(ell(16, 108, nr + 2, nr, 8), MOUTH, "p_nos", outline=False)
    # mouth
    if expr == "shock":
        s += open_mouth(-6, 128 + (26 + drop) / 2 - 6, 54, 26 + drop, "p_mo", shape_="o", nteeth=6)
    elif expr == "anger":
        s += open_mouth(-6, 128 + (22 + drop) / 2 - 6, 70, 22 + drop, "p_ma", shape_="rect", nteeth=7)
    elif expr == "smug":
        s += grin(-6, 132, 76, 30, "p_grin", nteeth=7)
    elif expr == "sick":
        s += frown(-6, 142, 44, "p_frown")
    else:
        s += ink([(-30, 140), (-6, 143), (20, 138)], 3.2, "p_mouth")
    # pencil moustache with curled tips
    ly = -6 if expr == "smug" else 0
    s += ink([(-6, 124 + ly), (-30, 122 + ly), (-46, 118 + ly), (-52, 110 + ly), (-46, 106 + ly)], 3.6, "p_must_l", taper=(0.05, 0.4))
    s += ink([(-2, 124 + ly), (24, 121 + ly), (40, 116 + ly), (46, 108 + ly), (40, 104 + ly)], 3.6, "p_must_r", taper=(0.05, 0.4))
    # brows: thin, high
    bb = {"neutral": (0, -56, 4), "blink": (0, -56, 4), "anger": (10, -46, 0), "smug": (-4, -62, 8),
          "shock": (-2, -84, 14), "sick": (-10, -58, 0)}[expr]
    s += brow(-38, bb[1], 40, -bb[0], ("p_brow", -1), 4.6, barbed=False, arch=bb[2])
    s += brow(38, bb[1] - (8 if expr == "smug" else 0), 40, bb[0], ("p_brow", 1), 4.6, barbed=False, arch=bb[2])
    return s


def pell_body():
    s = ""
    coat = [(-90, 0), (-140, 60), (-150, 300), (-140, 600), (140, 600), (150, 300), (140, 60), (90, 0)]
    s += shape(coat, CREAM, "pb_coat", w=4.2, breaks=3)
    s += shape([(60, 20), (130, 70), (142, 300), (132, 590), (70, 590), (90, 300)], CREAM_SH, "pb_coat_sh", outline=False)
    s += shape([(-40, 0), (40, 0), (24, 160), (0, 190), (-24, 160)], COBALT, "pb_shirt", w=3.2)
    # bow tie
    s += shape([(0, 30), (-40, 12), (-40, 52)], RED, "pb_bow_l", w=2.8) + shape([(0, 30), (40, 12), (40, 52)], RED, "pb_bow_r", w=2.8)
    s += shape(ell(0, 30, 9, 10, 8), RED_SH, "pb_knot", w=2.4)
    s += ink([(-40, 0), (-14, 190), (-4, 600)], 3.0, "pb_lapel_l") + ink([(40, 0), (14, 190), (6, 600)], 3.0, "pb_lapel_r")
    for k in range(3):
        s += shape(ell(26, 250 + k * 90, 7, 7, 8), GOLD, ("pb_btn", k), w=1.8, breaks=1)
    s += shape([(-120, 300), (-60, 300), (-62, 340), (-118, 340)], CREAM_SH, "pb_pocket", w=2.6)
    s += ink([(-100, 296), (-98, 270)], 3.6, "pb_pen", col=COBALT)
    s += shape([(-110, 600), (-100, 760), (-50, 760), (-40, 600)], COBALT_D, "pb_legl", w=3.6)
    s += shape([(40, 600), (50, 760), (100, 760), (110, 600)], COBALT_D, "pb_legr", w=3.6)
    s += shape(ell(-80, 768, 50, 15, 10), INK, "pb_shoe_l", outline=False) + shape(ell(84, 768, 50, 15, 10), INK, "pb_shoe_r", outline=False)
    return s


def pell_arm(side=1, ang=0.0, lit=True, pose="open"):
    col = CREAM if lit else CREAM_SH
    s = shape([(-24, -6), (24, -8), (30, 150), (26, 280), (-24, 284), (-30, 150)], col, ("pa", side), w=3.8)
    s += ink([(-6, 120), (2, 150)], 1.8, ("pa_crease", side))
    s += hand(0, 318, 0.95, math.pi if pose in ("open","fist") else 0, lit, False, pose, ("ph", side, pose), flip=side)
    return f'<g transform="rotate({ang:.1f})">{s}</g>'


# ======================================================================= NANA ROSE
def rose_head(expr="neutral", look=(0, 0)):
    drop = {"shock": 46, "anger": 24}.get(expr, 0)
    jw = jaw_warp(70, 130, drop)
    s = ""
    # wide squat round head
    head = [(-150, -60), (-170, 20), (-160, 100), (-120, 150), (-50, 172), (50, 172), (120, 150), (160, 100), (170, 20), (150, -60), (0, -100)]
    with warp(jw):
        s += shape(head, SKIN, "r_head", w=4.2, breaks=3)
        s += shape([(130, -20), (166, 30), (158, 96), (118, 146), (130, 70)], SKIN_SH, "r_sh", outline=False)
        # big round cheeks catching light
        s += shape(ell(-98, 52, 40, 30, 12, 0.06, "r_ch_l"), SKIN_LT, "r_ch_l", outline=False)
        s += shape(ell(98, 54, 34, 26, 12, 0.06, "r_ch_r"), SKIN_LT, "r_ch_r", outline=False)
        s += ink(arc(-98, 52, 44, 34, 30, 120, 6), 2.0, "r_chl_l") + ink(arc(98, 54, 38, 30, 60, 150, 6), 2.0, "r_chl_r")
        s += ink(arc(0, 150, 48, 16, 20, 160, 7), 2.0, "r_chin")
        s += ink([(-34, 58), (-52, 100), (-58, 128)], 2.6, "r_fold_l") + ink([(34, 58), (52, 100), (58, 128)], 2.6, "r_fold_r")
        s += dot(70, 120, 4.2)  # mole
    # gold hoop earrings
    for side in (-1, 1):
        s += ink(arc(side * 168, 90, 16, 22, 0, 360, 14), 4.2, ("r_hoop", side), col=GOLD)
        s += sparkle(side * 168 - 6, 74, 6)
    estate = {"neutral": "open", "blink": "closed", "anger": "angry", "smug": "squint", "shock": "shock", "sick": "sad"}[expr]
    for side, x in ((-1, -40), (1, 40)):
        s += eye(x, 0, 13, estate, look, 0.5, side, ("r_eye", side))
        if estate != "shock":
            s += bags(x, 0, 13, 2, ("r_bag", side))
            s += ink([(x + side * 18, -4), (x + side * 30, -10)], 1.6, ("r_crow1", side)) + ink([(x + side * 18, 4), (x + side * 30, 6)], 1.6, ("r_crow2", side))
    # small button nose
    s += shape([(-6, 14), (6, 14), (20, 46), (0, 58), (-20, 46)], SKIN, "r_nose", w=3.4)
    s += dot(-9, 50, 3.4, MOUTH) + dot(9, 50, 3.4, MOUTH)
    if expr == "shock":
        s += open_mouth(0, 80 + (24 + drop) / 2 - 6, 52, 24 + drop, "r_mo", nteeth=5, gold=1)
    elif expr == "anger":
        s += open_mouth(0, 80 + (20 + drop) / 2 - 6, 66, 20 + drop, "r_ma", shape_="rect", nteeth=6, gold=1)
    elif expr == "smug":
        s += grin(0, 84, 86, 34, "r_grin", gold=3, nteeth=7)
    elif expr == "sick":
        s += frown(0, 92, 40, "r_frown")
    else:
        s += ink([(-24, 90), (0, 96), (24, 89)], 3.2, "r_mouth") + ink(arc(0, 96, 12, 5, 20, 160, 5), 1.6, "r_lip")
    bb = {"neutral": (0, -34, 2), "blink": (0, -34, 2), "anger": (10, -24, 0), "smug": (-3, -38, 6),
          "shock": (-2, -64, 12), "sick": (-10, -34, 0)}[expr]
    s += brow(-40, bb[1], 38, -bb[0], ("r_brow", -1), 4.0, barbed=False, arch=bb[2], col="#8a8f9e")
    s += brow(40, bb[1], 38, bb[0], ("r_brow", 1), 4.0, barbed=False, arch=bb[2], col="#8a8f9e")
    s += brow(-40, bb[1] + 1, 36, -bb[0], ("r_brow2", -1), 1.8, barbed=True, arch=bb[2])
    s += brow(40, bb[1] + 1, 36, bb[0], ("r_brow2", 1), 1.8, barbed=True, arch=bb[2])
    # towel turban: cream with red stripes, knot on top
    tur = [(-158, -40), (-176, -110), (-140, -190), (-60, -232), (40, -236), (130, -200), (176, -120), (160, -40), (60, -60), (-60, -60)]
    s += shape(tur, CREAM, "r_tur", w=4.2)
    s += shape([(60, -220), (140, -190), (174, -120), (158, -46), (100, -56), (130, -130)], CREAM_SH, "r_tur_sh", outline=False)
    for k in range(3):
        s += ink([(-150 + k * 10, -70 - k * 40), (-60, -100 - k * 44), (40, -110 - k * 42), (150, -72 - k * 40)], 5.0, ("r_stripe", k), col=RED, taper=(0.05, 0.05))
    s += ink([(-120, -60), (-40, -150), (70, -226)], 2.4, "r_fold1") + ink([(-60, -60), (30, -150), (130, -196)], 2.2, "r_fold2")
    s += shape(ell(10, -250, 46, 30, 12, 0.08, "r_knot"), CREAM, "r_knot", w=3.6)
    s += ink(arc(10, -250, 26, 14, 200, 340, 6), 1.8, "r_knot_l")
    s += dash_row((-140, -48), (150, -50), step=10, L=5, seed="r_terry", col=CREAM_SH)
    return s


def rose_body():
    s = ""
    robe = [(-110, 0), (-200, 80), (-230, 260), (-210, 420), (210, 420), (230, 260), (200, 80), (110, 0)]
    s += shape(robe, COBALT, "rb_robe", w=4.4, breaks=3)
    s += shape([(100, 40), (200, 100), (226, 260), (208, 412), (120, 412), (160, 240)], COBALT_D, "rb_sh", outline=False)
    R = rng("rb_flowers")
    for k in range(16):
        x, y = R.uniform(-180, 180), R.uniform(60, 390)
        s += flower(x, y, 15, CREAM if k % 3 else RED, ("rb_f", k))
    s += shape([(-40, 0), (40, 0), (0, 120)], SKIN, "rb_v", w=3.0)
    s += ink([(-40, 0), (10, 150), (40, 420)], 3.2, "rb_lap")
    s += shape([(-214, 236), (0, 246), (214, 236), (212, 266), (0, 276), (-212, 266)], RED, "rb_belt", w=3.0)
    s += shape(ell(-60, 300, 40, 18, 10), RED, "rb_knot", w=2.6)
    s += shape(ell(-80, 432, 50, 18, 10), RED, "rb_slip_l", w=3.2) + shape(ell(80, 432, 50, 18, 10), RED_SH, "rb_slip_r", w=3.2)
    s += fur(arc(-80, 426, 50, 12, 190, 350, 9), "rb_slipfur_l", 5) + fur(arc(80, 426, 50, 12, 190, 350, 9), "rb_slipfur_r", 5)
    return s


def rose_arm(side=1, ang=0.0, lit=True, pose="open"):
    col = COBALT if lit else COBALT_D
    s = shape([(-34, -6), (34, -8), (40, 100), (34, 180), (-30, 184), (-40, 100)], col, ("ra", side), w=3.8)
    s += flower(0, 90, 12, CREAM, ("ra_f", side))
    s += hand(0, 220, 0.9, math.pi if pose in ("open","fist") else 0, lit, side < 0, pose, ("rh", side, pose), flip=side)
    return f'<g transform="rotate({ang:.1f})">{s}</g>'


CAST = {
    "toma": dict(head=toma_head, body=toma_body, arm=toma_arm, neck=(0, 0), head_off=(0, -290), sh=((-248, 80), (248, 80))),
    "pell": dict(head=pell_head, body=pell_body, arm=pell_arm, neck=(0, 0), head_off=(0, -240), sh=((-130, 50), (130, 50))),
    "rose": dict(head=rose_head, body=rose_body, arm=rose_arm, neck=(0, 0), head_off=(0, -150), sh=((-185, 70), (185, 70))),
}


def full_figure(name, expr="neutral", arms=(8, -8), poses=("open", "open"), look=(0, 0)):
    c = CAST[name]
    hx, hy = c["head_off"]
    (lx, ly), (rx, ry) = c["sh"]
    s = c["body"]()
    s = g(c["arm"](-1, arms[0], True, poses[0]), f"translate({lx},{ly})") + s if False else s
    out = g(c["arm"](1, arms[1], False, poses[1]), f"translate({rx},{ry})")
    out += s
    out += g(c["head"](expr, look), f"translate({hx},{hy})")
    out += g(c["arm"](-1, arms[0], True, poses[0]), f"translate({lx},{ly})")
    return out
