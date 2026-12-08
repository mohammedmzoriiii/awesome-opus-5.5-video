"""Sets, each built in depth layers (sky, back, mid, fg) on a 1400x2300 canvas.
Light is always two flat tones split by hard diagonal edges."""
import math
from kit import *

W, H = 1400, 2300
FLOOR_Y = 1700

# derived tones (tints/shades of the locked hues only)
NIGHT_SKY = "#16245a"
DAY_SKY = "#bcd0ef"
SNOW = "#eef0f7"
SNOW_SH = "#aeb6e0"
SALMON_LIT = "#f2a48c"      # night: lit surfaces pink/salmon
WOOD = "#b8673e"            # gold-red mid tone for wood
WOOD_SH = "#7d3f2c"
GLOW = "#ff9d6a"


def rect(x0, y0, x1, y1, fill, seed, outline=True, w=3.4, jit=0.8):
    return shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, seed, w=w, outline=outline, jit=jit, breaks=2, smooth=False)


def poly(pts, fill, seed, op=None):
    return shape(pts, fill, seed, outline=False, jit=0.6, op=op, smooth=False)


def planks(y0, y1, fill, shade, seed, n=9):
    s = rect(-20, y0, W + 20, y1, fill, (seed, "fl"), outline=False)
    for k in range(n):
        y = y0 + (y1 - y0) * (k / n) ** 1.3
        s += ink([(-10, y), (W / 2, y + 2), (W + 10, y)], 2.2, (seed, "pl", k))
        R = rng(seed, "seam", k)
        for j in range(3):
            x = R.uniform(0, W)
            yy = y0 + (y1 - y0) * (((k + 1) / n) ** 1.3)
            s += ink([(x, y + 3), (x + R.uniform(-8, 8), yy - 3)], 1.8, (seed, "ps", k, j))
    s += grain(0, y0, W, y1, 80, (seed, "gr"), vertical=False)
    return s


def moon(cx, cy, r, seed):
    s = ""
    for k, (rr, op) in enumerate([(3.2, 0.07), (2.4, 0.09), (1.8, 0.12), (1.35, 0.16)]):
        s += f'<circle cx="{cx}" cy="{cy}" r="{r * rr:.0f}" fill="{CREAM}" fill-opacity="{op}"/>'
    s += shape(ell(cx, cy, r, r, 18, 0.01, seed), CREAM, seed, w=2.6)
    s += shape(ell(cx + r * 0.3, cy - r * 0.2, r * 0.22, r * 0.18, 10), CREAM_SH, (seed, "c1"), outline=False)
    s += shape(ell(cx - r * 0.35, cy + r * 0.3, r * 0.15, r * 0.12, 10), CREAM_SH, (seed, "c2"), outline=False)
    return s


def sun(cx, cy, r, seed):
    s = ""
    for k, (rr, op) in enumerate([(3.0, 0.10), (2.2, 0.14), (1.6, 0.2)]):
        s += f'<circle cx="{cx}" cy="{cy}" r="{r * rr:.0f}" fill="#fff6dc" fill-opacity="{op}"/>'
    s += shape(ell(cx, cy, r, r, 18, 0.01, seed), "#fff1c8", seed, w=2.2)
    return s


def stars(seed, n=40, y1=900):
    R = rng("stars", seed)
    return "".join(dot(R.uniform(0, W), R.uniform(0, y1), R.uniform(1.2, 2.6), CREAM, R.uniform(0.4, 0.9)) for _ in range(n))


def frost(x0, y0, x1, y1, seed):
    s = ""
    R = rng("frost", seed)
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        for k in range(14):
            a = R.uniform(0, 6.28)
            r = R.uniform(4, 60)
            x, y = cx + math.cos(a) * r * (1 if cx == x0 else -1) * abs(math.cos(a)), cy + math.sin(a) * r * (1 if cy == y0 else -1) * abs(math.sin(a))
            s += ink([(x, y), (x + R.uniform(-8, 8), y + R.uniform(-8, 8))], 1.8, (seed, cx, cy, k), col="#e8eeff", op=0.8)
    return s


def window(x0, y0, x1, y1, sky, seed, night=True, open_=False):
    s = rect(x0 - 26, y0 - 26, x1 + 26, y1 + 26, WOOD, (seed, "frame"), w=4)
    s += rect(x0, y0, x1, y1, sky, (seed, "glass"), w=3)
    return s


def window_bars(x0, y0, x1, y1, seed):
    s = rect((x0 + x1) / 2 - 9, y0, (x0 + x1) / 2 + 9, y1, WOOD, (seed, "mv"), w=2.6)
    s += rect(x0, (y0 + y1) / 2 - 9, x1, (y0 + y1) / 2 + 9, WOOD, (seed, "mh"), w=2.6)
    s += grain(x0 - 20, y0 - 20, x1 + 20, y0, 10, (seed, "fg"), vertical=False)
    return s


def plaster(x0, y0, x1, y1, seed, n=60, col=None):
    return ticks(((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2), n, 5, 0.3, (seed, "pt"), w=1.6, col=col)


# ======================================================================= BEDROOM, NIGHT
def bedroom_night():
    L = {}
    sky = rect(-20, -20, W + 20, H + 20, NIGHT_SKY, "bn_sky", outline=False)
    L["sky"] = sky
    # back wall: cobalt shadow, salmon lit wedge from the heater glow (hard diagonal)
    b = rect(-20, -20, W + 20, FLOOR_Y, COBALT_D, "bn_wall", outline=False)
    b += poly([(380, FLOOR_Y), (1400, 520), (1420, 520), (1420, FLOOR_Y)], "#7c4b8a", "bn_lit2")
    b += poly([(620, FLOOR_Y), (1420, 900), (1420, FLOOR_Y)], SALMON_LIT, "bn_lit")
    b += plaster(0, 0, W, FLOOR_Y, "bn_pl", 90, col=FINE)
    # window with moon, frost, closed tight
    wx0, wy0, wx1, wy1 = 170, 420, 690, 1000
    b += window(wx0, wy0, wx1, wy1, NIGHT_SKY, "bn_win")
    b += f'<g>{stars("bn", 18, 0)}</g>'
    R = rng("bn_st")
    for k in range(14):
        b += dot(R.uniform(wx0 + 10, wx1 - 10), R.uniform(wy0 + 10, wy1 - 200), R.uniform(1.3, 2.6), CREAM, 0.8)
    b += moon(540, 560, 60, "bn_moon")
    # snowy rooftops seen through glass
    b += poly([(wx0, 880), (300, 820), (420, 860), (560, 800), (wx1, 850), (wx1, wy1), (wx0, wy1)], "#2a3a7c", "bn_roofs")
    b += poly([(wx0, 880), (300, 820), (420, 860), (560, 800), (wx1, 850), (wx1, 870), (560, 822), (420, 880), (300, 842), (wx0, 900)], SNOW_SH, "bn_roofsnow")
    b += window_bars(wx0, wy0, wx1, wy1, "bn_win")
    b += frost(wx0 + 6, wy0 + 6, wx1 - 6, wy1 - 6, "bn_frost")
    # curtains, drawn shut-ish, brocade scrolls
    for side, x in ((-1, 90), (1, 770)):
        c = [(x - 70, 360), (x + 70, 360), (x + 60 + side * 20, 1150), (x - 60 + side * 20, 1150)]
        b += shape(c, RED, ("bn_cur", side), w=3.6)
        for k in range(6):
            b += scroll(x + (k % 2) * 30 - 15, 440 + k * 120, 14, ("bn_sc", side, k), col=GOLD)
        for k in range(3):
            b += ink([(x - 40 + k * 40, 380), (x - 30 + k * 40 + side * 10, 1130)], 1.8, ("bn_cf", side, k))
    b += rect(20, 340, 860, 366, GOLD_SH, "bn_rod")
    # picture frame with medallion
    b += rect(1010, 360, 1250, 560, GOLD, "bn_frame", w=3.6)
    b += rect(1036, 386, 1224, 534, COBALT, "bn_pic", w=2.4)
    b += medallion(1130, 460, 44, "bn_med", fill=CREAM)
    L["back"] = b
    # floor + bed + heater
    m = planks(FLOOR_Y, H + 20, WOOD_SH, WOOD_SH, "bn_floor")
    m += poly([(620, FLOOR_Y), (1420, FLOOR_Y), (1420, 2300), (300, 2300)], WOOD, "bn_floorlit")
    m += grain(700, FLOOR_Y, 1400, 2300, 40, "bn_flg", vertical=False)
    # bed with plaid blanket (left)
    m += rect(-40, 1300, 560, 1420, WOOD, "bn_headb", w=4)
    m += shape([(-40, 1420), (600, 1420), (640, 1840), (-40, 1840)], CREAM, "bn_sheet", w=4)
    blanket = [(-40, 1520), (620, 1500), (660, 1900), (-40, 1920)]
    m += shape(blanket, RED, "bn_blanket", w=4)
    for k in range(6):  # plaid: cobalt bands + cream thin lines
        x = 30 + k * 105
        m += poly([(x, 1508), (x + 30, 1506), (x + 40, 1910), (x + 10, 1912)], COBALT, ("bn_pv", k), op=0.55)
        m += ink([(x + 50, 1508), (x + 62, 1906)], 1.6, ("bn_pvl", k), col=CREAM)
    for k in range(4):
        y = 1580 + k * 90
        m += poly([(-40, y), (630, y - 10), (634, y + 26), (-40, y + 34)], COBALT, ("bn_ph", k), op=0.55)
        m += ink([(-40, y + 54), (640, y + 46)], 1.6, ("bn_phl", k), col=CREAM)
    m += shape(ell(140, 1460, 130, 50, 14, 0.06, "bn_pillow"), CREAM, "bn_pillow", w=3.6)
    m += ink(arc(140, 1470, 90, 26, 200, 340, 7), 1.8, "bn_pillow_c")
    L["mid"] = m
    L["heater"] = heater(1060, 1520)
    L["fg"] = ""
    return L


def heater(cx, cy, s=1.0, glow=1.0):
    """Kerosene heater: gold drum, glowing red grill, a sparkle glint."""
    out = ""
    out += f'<circle cx="0" cy="40" r="260" fill="{GLOW}" fill-opacity="{0.10 * glow:.2f}"/>'
    out += f'<circle cx="0" cy="40" r="170" fill="{GLOW}" fill-opacity="{0.13 * glow:.2f}"/>'
    out += shape([(-120, -60), (120, -60), (130, 220), (-130, 220)], GOLD, "ht_body", w=4.2)
    out += shape([(50, -60), (120, -60), (130, 220), (70, 220)], GOLD_SH, "ht_sh", outline=False)
    out += shape(ell(0, -60, 120, 26, 16, 0.02, "ht_top"), GOLD, "ht_top", w=3.6)
    out += shape(ell(0, -64, 60, 12, 12), INK, "ht_vent", outline=False)
    out += rect(-84, 0, 84, 150, RED, "ht_grill", w=3.4)
    out += rect(-70, 14, 70, 136, GLOW, "ht_glow", outline=False)
    for k in range(7):
        out += ink([(-70, 22 + k * 18), (70, 22 + k * 18)], 2.0, ("ht_bar", k))
    for k in range(5):
        out += ink([(-56 + k * 28, 14), (-56 + k * 28, 136)], 1.8, ("ht_vbar", k))
    out += shape([(-140, 214), (140, 214), (130, 250), (-130, 250)], INK, "ht_base", outline=False)
    out += ink([(-90, -120), (-60, -150), (0, -170), (60, -150), (90, -120)], 4.2, "ht_handle")
    out += sparkle(-70, -40, 16)
    return g(out, f"translate({cx},{cy}) scale({s})")


# ======================================================================= KITCHEN, DAY
def kitchen_day():
    L = {}
    L["sky"] = rect(-20, -20, W + 20, H + 20, DAY_SKY, "kd_sky", outline=False)
    b = rect(-20, -20, W + 20, FLOOR_Y, PERI, "kd_wall", outline=False)  # blue-violet shadow
    b += plaster(0, 0, W, FLOOR_Y, "kd_pl", 80, col=FINE)
    wx0, wy0, wx1, wy1 = 760, 380, 1220, 900
    b += window(wx0, wy0, wx1, wy1, DAY_SKY, "kd_win", night=False)
    b += sun(900, 520, 40, "kd_sun")
    b += poly([(wx0, 780), (900, 720), (1050, 760), (wx1, 700), (wx1, wy1), (wx0, wy1)], SNOW, "kd_snowhill")
    b += poly([(wx0, 820), (880, 790), (wx1, 812), (wx1, wy1), (wx0, wy1)], SNOW_SH, "kd_snowhill2")
    b += window_bars(wx0, wy0, wx1, wy1, "kd_win")
    # one shaft: warm patch falling on the cool wall and floor (hard diagonal edges)
    b += poly([(wx0, wy1 + 30), (wx1, wy1 + 30), (640, FLOOR_Y), (140, FLOOR_Y)], CREAM, "kd_shaft", op=0.9)
    # tiled backsplash
    b += rect(-20, 1100, W + 20, 1380, CREAM_SH, "kd_tiles", outline=False)
    for k in range(20):
        b += ink([(k * 74, 1104), (k * 74 + 1, 1376)], 1.6, ("kd_tv", k))
    for k in range(4):
        b += ink([(-10, 1104 + k * 70), (W + 10, 1104 + k * 70)], 1.6, ("kd_th", k))
    # shelf with jars
    b += rect(60, 560, 620, 590, WOOD, "kd_shelf")
    for k, col in enumerate([RED, GOLD, COBALT, CREAM]):
        b += shape([(90 + k * 130, 560), (90 + k * 130, 450), (170 + k * 130, 450), (170 + k * 130, 560)], col, ("kd_jar", k), w=3.2)
        b += rect(86 + k * 130, 430, 174 + k * 130, 452, WOOD_SH, ("kd_lid", k), w=2.6)
    L["back"] = b
    m = planks(FLOOR_Y, H + 20, WOOD_SH, WOOD_SH, "kd_floor")
    m += poly([(140, FLOOR_Y), (640, FLOOR_Y), (720, 2300), (0, 2300)], WOOD, "kd_floorlit")
    # counter / table
    m += shape([(-40, 1380), (W + 40, 1380), (W + 40, 1440), (-40, 1440)], WOOD, "kd_top", w=4)
    m += rect(-40, 1440, W + 40, FLOOR_Y + 20, WOOD_SH, "kd_cab", w=4)
    for k in range(5):
        m += rect(30 + k * 280, 1480, 270 + k * 280, 1680, WOOD, ("kd_door", k), w=3)
        m += dot(250 + k * 280, 1580, 6, GOLD)
    m += grain(0, 1380, W, 1440, 30, "kd_tg", vertical=False)
    # kettle + jug + glass on the counter
    m += kettle(1150, 1300)
    m += jug(380, 1250)
    m += glass(560, 1330, 0.8)
    L["mid"] = m
    L["fg"] = ""
    return L


def kettle(cx, cy):
    s = shape([(-80, 70), (-90, -10), (-50, -60), (50, -60), (90, -10), (80, 70)], RED, "kt_body", w=4)
    s += shape([(30, -50), (80, -10), (76, 64), (40, 64)], RED_SH, "kt_sh", outline=False)
    s += shape([(80, -10), (150, -60), (160, -50), (90, 20)], RED, "kt_spout", w=3.2)
    s += ink([(-60, -60), (-40, -110), (40, -110), (60, -60)], 5, "kt_handle")
    s += sparkle(-50, -20, 12)
    return g(s, f"translate({cx},{cy})")


def jug(cx, cy):
    s = shape([(-70, 130), (-80, -20), (-60, -110), (60, -110), (80, -20), (70, 130)], CREAM, "jg_body", w=4)
    s += shape([(-72, -10), (72, -10), (66, 126), (-64, 126)], "#9fb4e6", "jg_water", outline=False, op=0.8)
    s += ink([(-72, -10), (0, -4), (72, -10)], 2.0, "jg_wl")
    s += ink([(80, -60), (130, -40), (120, 50), (76, 60)], 5, "jg_handle")
    s += shape([(-60, -110), (-100, -130), (-66, -96)], CREAM, "jg_lip", w=2.4)
    s += sparkle(-40, -60, 12)
    return g(s, f"translate({cx},{cy})")


def glass(cx, cy, full=0.8, s=1.0, tilt=0.0):
    o = shape([(-42, -70), (42, -70), (34, 60), (-34, 60)], "#e8eefa", "gl_body", w=3.2, op=0.65)
    top = 60 - 128 * full
    if full > 0.02:
        o += shape([(-34 - 8 * (1 - (top + 70) / 130), top), (34 + 8 * (1 - (top + 70) / 130), top), (34, 58), (-34, 58)], "#9fb4e6", "gl_water", outline=False, op=0.85)
        o += ink([(-36, top), (36, top)], 1.6, "gl_wl")
    o += ink([(-26, -50), (-22, 30)], 2.4, "gl_hl", col="#ffffff", op=0.8)
    return g(o, f"translate({cx},{cy}) rotate({tilt}) scale({s})")


# ======================================================================= PHARMACY, DAY
def pharmacy_day():
    L = {}
    L["sky"] = rect(-20, -20, W + 20, H + 20, DAY_SKY, "ph_sky", outline=False)
    b = rect(-20, -20, W + 20, FLOOR_Y, PERI, "ph_wall", outline=False)
    b += poly([(-20, 300), (520, -20), (900, -20), (-20, 1200)], CREAM, "ph_shaft", op=0.85)  # door light, hard edges
    b += plaster(0, 0, W, 400, "ph_pl", 30, col=FINE)
    # shelves full of bottles and boxes
    R = rng("ph_bottles")
    for r in range(4):
        y = 520 + r * 240
        b += rect(40, y, 1360, y + 26, WOOD, ("ph_sh", r), w=3.4)
        b += grain(40, y, 1360, y + 26, 12, ("ph_shg", r), vertical=False)
        x = 70
        while x < 1300:
            kind = R.random()
            col = R.choice([RED, COBALT, GOLD, CREAM, COBALT_D])
            if kind < 0.5:
                h = R.uniform(110, 170)
                wd = R.uniform(46, 70)
                b += shape([(x, y), (x, y - h * 0.7), (x + wd * 0.3, y - h * 0.8), (x + wd * 0.3, y - h), (x + wd * 0.7, y - h), (x + wd * 0.7, y - h * 0.8), (x + wd, y - h * 0.7), (x + wd, y)],
                           col, ("ph_b", r, x), w=3)
                b += rect(x + 8, y - h * 0.5, x + wd - 8, y - h * 0.25, CREAM, ("ph_lab", r, x), w=1.8)
                if R.random() < 0.3:
                    b += sparkle(x + wd * 0.3, y - h * 0.6, 8)
                x += wd + R.uniform(10, 26)
            else:
                h = R.uniform(70, 120)
                wd = R.uniform(70, 110)
                b += rect(x, y - h, x + wd, y, col, ("ph_box", r, x), w=3)
                b += ink([(x + 10, y - h * 0.6), (x + wd - 10, y - h * 0.6)], 1.8, ("ph_boxl", r, x))
                x += wd + R.uniform(8, 20)
    # gold mortar-and-pestle sign
    b += mortar(700, 250)
    L["back"] = b
    m = planks(FLOOR_Y, H + 20, WOOD_SH, WOOD_SH, "ph_floor")
    m += shape([(-40, 1440), (W + 40, 1440), (W + 40, 1500), (-40, 1500)], WOOD, "ph_ctop", w=4)
    m += rect(-40, 1500, W + 40, FLOOR_Y + 60, RED, "ph_counter", w=4)
    m += poly([(700, 1500), (W + 40, 1500), (W + 40, FLOOR_Y + 60), (1000, FLOOR_Y + 60)], RED_SH, "ph_csh")
    for k in range(6):
        m += medallion(120 + k * 240, 1620, 40, ("ph_cm", k))
    m += grain(0, 1440, W, 1500, 30, "ph_cg", vertical=False)
    L["mid"] = m
    L["fg"] = ""
    return L


def mortar(cx, cy):
    s = shape([(-120, -20), (120, -20), (90, 80), (40, 110), (-40, 110), (-90, 80)], GOLD, "mo_bowl", w=4)
    s += shape([(40, -20), (120, -20), (90, 80), (40, 110)], GOLD_SH, "mo_sh", outline=False)
    s += rect(-60, 110, 60, 140, GOLD, "mo_base", w=3.4)
    s += shape([(20, -30), (110, -150), (140, -130), (50, -10)], GOLD, "mo_pestle", w=3.6)
    s += sparkle(-60, 20, 18)
    return g(s, f"translate({cx},{cy})")


# ======================================================================= STREET, DAY (snow)
def street_day():
    L = {}
    sky = rect(-20, -20, W + 20, H + 20, DAY_SKY, "sd_sky", outline=False)
    sky += sun(1050, 380, 70, "sd_sun")
    # low grey-lilac cloud bank half covering the sun
    sky += shape([(600, 520), (760, 400), (900, 450), (1040, 380), (1250, 440), (1420, 400), (1420, 620), (600, 620)], CREAM_SH, "sd_cloud", w=3)
    L["sky"] = sky
    b = ""
    # distant roofs
    b += poly([(-20, 1100), (180, 900), (380, 1100), (500, 960), (700, 1100), (820, 980), (1000, 1100), (1200, 940), (1420, 1100), (1420, 1500), (-20, 1500)], PERI, "sd_far")
    b += poly([(-20, 1100), (180, 900), (380, 1100), (360, 1110), (180, 930), (-20, 1124)], SNOW, "sd_farsnow")
    b += poly([(500, 960), (700, 1100), (680, 1110), (500, 990), (380, 1100), (396, 1092)], SNOW, "sd_farsnow2")
    # birds
    L["back"] = b
    m = ""
    # stone wall: broken course lines and cracks, sunlit / shadow split by a hard diagonal
    m += rect(-20, 1100, W + 20, 1760, SKIN_LT, "sd_wall", w=4)
    m += poly([(-20, 1100), (300, 1100), (900, 1760), (-20, 1760)], PERI, "sd_wallsh")
    m += masonry(0, 1100, W, 1760, 50, 110, "sd_mason")
    m += crack(820, 1240, 140, 1.2, "sd_crack1") + crack(260, 1480, 120, 0.6, "sd_crack2")
    m += poly([(-20, 1080), (W + 20, 1070), (W + 20, 1120), (-20, 1124)], SNOW, "sd_wallsnow")
    m += ink([(-20, 1120), (400, 1126), (900, 1114), (W + 20, 1118)], 2.6, "sd_wsl")
    # lamp post with glint
    m += rect(1180, 700, 1210, 1800, COBALT_D, "sd_post", w=3.4)
    m += shape([(1140, 700), (1250, 700), (1230, 600), (1160, 600)], GOLD, "sd_lamp", w=3.4)
    m += sparkle(1175, 650, 14)
    # snowy ground
    m += shape([(-40, 1740), (400, 1720), (900, 1750), (W + 40, 1730), (W + 40, H + 40), (-40, H + 40)], SNOW, "sd_ground", w=4)
    m += poly([(-40, 1840), (500, 1820), (W + 40, 1860), (W + 40, 1900), (-40, 1900)], SNOW_SH, "sd_rut")
    m += ticks((700, 2000, 680, 200), 60, 8, 0.0, "sd_snowt", w=1.6, col=PERI)
    L["mid"] = m
    L["fg"] = ""
    return L


def birds(t, seed=0, n=5, x0=200, y0=300):
    s = ""
    R = rng("birds", seed)
    for k in range(n):
        x = (x0 + k * 140 + t * 60 * R.uniform(0.8, 1.2)) % (W + 200) - 100
        y = y0 + R.uniform(-80, 80) + 10 * math.sin(t * 2 + k)
        fl = 10 * math.sin(t * 9 + k * 1.7)
        s += ink([(x - 18, y - fl), (x - 6, y - 2), (x, y + 3), (x + 6, y - 2), (x + 18, y - fl)], 3.2, ("bird", seed, k), taper=(0.3, 0.3))
    return s


# ======================================================================= BATHROOM (steam)
def bathroom():
    L = {}
    L["sky"] = rect(-20, -20, W + 20, H + 20, DAY_SKY, "bt_sky", outline=False)
    b = rect(-20, -20, W + 20, FLOOR_Y, COBALT, "bt_wall", outline=False)
    # tiles
    for k in range(20):
        b += ink([(k * 90, 0), (k * 90 + 1, FLOOR_Y)], 1.8, ("bt_tv", k), col=COBALT_D)
    for k in range(20):
        b += ink([(-10, k * 90), (W + 10, k * 90)], 1.8, ("bt_th", k), col=COBALT_D)
    # small high window, one warm shaft across the cool room
    b += window(980, 260, 1240, 520, DAY_SKY, "bt_win", night=False)
    b += window_bars(980, 260, 1240, 520, "bt_win")
    b += poly([(980, 540), (1240, 540), (720, FLOOR_Y), (260, FLOOR_Y)], CREAM, "bt_shaft", op=0.55)
    # shower pipe + gold head with glint
    b += ink([(300, 200), (300, 560), (420, 560)], 12, "bt_pipe", col=GOLD_SH, taper=(0, 0))
    b += shape([(380, 540), (500, 540), (520, 610), (360, 610)], GOLD, "bt_head", w=3.6)
    for k in range(6):
        b += dot(380 + k * 26, 602, 3.4, INK)
    b += sparkle(410, 560, 14)
    # medallion-pattern curtain (right)
    L["back"] = b
    m = rect(-20, FLOOR_Y, W + 20, H + 20, CREAM, "bt_floor", outline=False)
    for k in range(16):
        m += ink([(k * 100 - 200, FLOOR_Y), (k * 140 - 500, H)], 1.8, ("bt_ft", k), col=CREAM_SH)
    # tub
    m += shape([(-40, 1360), (980, 1360), (940, 1760), (-40, 1760)], CREAM, "bt_tub", w=4.4)
    m += poly([(600, 1360), (980, 1360), (940, 1760), (700, 1760)], CREAM_SH, "bt_tubsh")
    m += rect(-40, 1340, 1000, 1380, CREAM, "bt_rim", w=4)
    m += sparkle(120, 1356, 12)
    m += rect(1080, 200, 1400, 1760, CREAM, "bt_curtain", w=4)
    for k in range(6):
        for j in range(3):
            m += medallion(1140 + j * 100, 300 + k * 240, 32, ("bt_cm", k, j), fill=RED)
    for k in range(4):
        m += ink([(1120 + k * 80, 220), (1130 + k * 80, 1740)], 1.8, ("bt_cf", k))
    L["mid"] = m
    L["fg"] = ""
    return L


def steam(t, seed, cx=600, cy=900, n=7, spread=500, op=0.45):
    """Drifting steam puffs (cream, translucent, inked lightly)."""
    s = ""
    R = rng("steam", seed)
    for k in range(n):
        ph = R.random()
        life = (t * 0.25 + ph) % 1.0
        x = cx + R.uniform(-spread, spread) + 40 * math.sin(t + k)
        y = cy - life * 600
        r = 50 + 90 * life
        o = op * math.sin(life * math.pi)
        pts = ell(x, y, r, r * 0.7, 12, 0.18, ("st", seed, k))
        s += f'<path d="{fmt(jitter_closed(pts, ("st", seed, k), 2))}" fill="#f6efe6" fill-opacity="{o:.2f}"/>'
        s += ink(arc(x, y, r * 0.8, r * 0.5, 200, 320, 6), 1.6, ("stl", seed, k), op=o * 0.8)
    return s


SETS = {"bedroom": bedroom_night, "kitchen": kitchen_day, "pharmacy": pharmacy_day, "street": street_day, "bathroom": bathroom}


def compose(name, t=0.0):
    L = SETS[name]()
    s = L["sky"] + L["back"] + L["mid"] + L.get("heater", "") + L["fg"]
    if name == "street":
        s += birds(t, 1)
    if name == "bathroom":
        s += steam(t, 1, 500, 1300)
    return s
