"""Design sheet: cast, expressions, hands, props, sets, locked palette."""
import sys
import kit
from kit import *
from cast import *
from props import *
import sets as S
from render import svg_doc, rasterize
from finish import finish
from PIL import Image

SW, SH = 2400, 4180
FONT = "DejaVu Serif"


def label(x, y, txt, size=34, col=INK, weight="bold", anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{txt}</text>'


def scaled(fn, x, y, sc, *a, **k):
    kit.LW = min(2.2, 1.15 / sc)
    out = g(fn(*a, **k), f"translate({x},{y}) scale({sc})")
    kit.LW = 1.0
    return out


body = ""
body += label(80, 110, "HOW ONE MAN MADE HIMSELF SICK ALL WINTER", 64)
body += label(80, 165, "Design sheet  ·  cast, expressions, hands, props, sets  ·  locked palette", 32, FINE, "normal")

# palette
x = 80
for name, c in PALETTE + SKIN_TONES + [("Ink", INK), ("Fine ink", FINE), ("Eye white", LILAC)]:
    body += shape([(x, 210), (x + 150, 210), (x + 150, 320), (x, 320)], c, ("sw", name), w=3, smooth=False)
    body += label(x, 352, name, 22) + label(x, 378, c, 20, FINE, "normal")
    x += 200

# --- cast lineup
body += label(80, 470, "CAST", 44)
body += scaled(full_figure, 420, 940, 0.62, "toma", "neutral", (6, -6)).replace("","")
body += scaled(full_figure, 1150, 900, 0.62, "pell", "smug", (6, -6))
body += scaled(full_figure, 1800, 1060, 0.62, "rose", "smug", (6, -6))
for xx, nm, d in ((420, "UNCLE TOMA (lead)", "huge · beanie + gold pompom · moustache"),
                  (1150, "DR. PELL", "thin &amp; tall · giant nose · gold specs"),
                  (1800, "NANA ROSE", "short &amp; round · towel turban · gold tooth")):
    body += label(xx, 1450, nm, 34, anchor="middle") + label(xx, 1488, d, 22, FINE, "normal", "middle")

# --- lead expressions
body += label(80, 1590, "UNCLE TOMA · six heads", 44)
for i, e in enumerate(EXPRS):
    body += scaled(toma_head, 230 + i * 385, 1900, 0.8, e)
    body += label(230 + i * 385, 2250, e, 28, FINE, "bold", "middle")

# --- supporting heads
body += label(80, 2350, "DR. PELL · NANA ROSE", 44)
for i, e in enumerate(EXPRS):
    body += scaled(pell_head, 230 + i * 385, 2560, 0.66, e)
    body += scaled(rose_head, 230 + i * 385, 2960, 0.58, e)
    body += label(230 + i * 385, 3120, e, 26, FINE, "bold", "middle")

# --- hands + props
body += label(80, 3200, "HANDS &amp; PROPS", 44)
body += scaled(lambda: hand(0, 0, 1, 0, True, True, "open", "hs1"), 140, 3420, 1.3)
body += scaled(lambda: hand(0, 0, 1, 0, False, False, "open", "hs2", flip=-1), 320, 3420, 1.3)
body += scaled(lambda: hand(0, 0, 1, 0, True, False, "fist", "hs3"), 500, 3440, 1.3)
body += scaled(lambda: hand(0, 0, 1, 0, True, True, "point", "hs4"), 660, 3420, 1.3)
body += g(S.glass(860, 3420, 0.8))
body += g(S.jug(1010, 3400))
body += pill_box(1250, 3420) + blister(1250, 3540, 0.8, -8)
body += capsule(1440, 3380, 1.2, 25)
body += virus(1600, 3420, 60)
body += thermometer(1770, 3420, 1.0, 15)
body += vitd_softgel(1900, 3360, 1.2, -15)
body += moisturizer(2080, 3420)
body += vial(2260, 3440, 1.0, 10)
body += kidney(870, 3570, 0.8) + co_cloud(1640, 3570, 0.8) + tissue_box(2050, 3570, 0.9)
body += g(S.heater(0, 0, 0.45), "translate(1440,3510)")

# --- sets
body += label(80, 3700, "SETS  (bedroom night · kitchen day · pharmacy · street · bathroom)", 40)
svg = svg_doc(SW, SH, body, CREAM)
img = rasterize(svg).convert("RGB")
x = 80
for n in S.SETS:
    im = rasterize(svg_doc(1400, 2300, S.compose(n, 1.0)), w=420).convert("RGB")
    img.paste(im.crop((0, 0, 420, 450)), (x, 3730))
    x += 450
out = finish(img, vignette=0.12)
out.save(sys.argv[1] if len(sys.argv) > 1 else "design_sheet.png")
