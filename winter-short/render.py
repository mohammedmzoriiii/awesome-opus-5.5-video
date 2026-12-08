import subprocess, io, os
from PIL import Image

BG = "#f3e4c4"


def svg_doc(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}{body}</svg>'


def rasterize(svg, w=None, h=None):
    args = ["rsvg-convert", "-f", "png"]
    if w:
        args += ["-w", str(w)]
    if h:
        args += ["-h", str(h)]
    p = subprocess.run(args, input=svg.encode(), capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA")
