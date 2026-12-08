"""Contact sheet: one still per shot (mid-shot), with timing and caption."""
import sys
from PIL import Image, ImageDraw, ImageFont
from shots import SHOTS, CAPTIONS, TOTAL
from engine import render_frame

def caption_at(t):
    for i, (txt, t0, t1) in enumerate(CAPTIONS):
        if t0 <= t < t1:
            return txt
    return None

TW, TH = 360, 640
cols = 7
rows = (len(SHOTS) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (TW + 16) + 16, rows * (TH + 70) + 16), (34, 22, 18))
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
for i, s in enumerate(SHOTS):
    tl = (s["t1"] - s["t0"]) * 0.62
    tg = s["t0"] + tl
    im = render_frame(s, tl, tg, caption_at(tg)).resize((TW, TH), Image.LANCZOS)
    x, y = 16 + (i % cols) * (TW + 16), 16 + (i // cols) * (TH + 70)
    sheet.paste(im, (x, y))
    d.text((x, y + TH + 8), f'{s["id"]} {s["framing"]}  {s["t0"]:.1f}-{s["t1"]:.1f}s', fill=(255, 226, 26), font=f)
    d.text((x, y + TH + 36), s["set"], fill=(243, 228, 196), font=f)
    print(s["id"], "done", flush=True)
sheet.save(sys.argv[1] if len(sys.argv) > 1 else "contact_sheet.png")
