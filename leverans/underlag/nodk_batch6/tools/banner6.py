"""Condensed white banner text with a dark outline and a cyan offset shadow (v67 'KÖP 2 FÅ 40% RABATT' style).
Size from the cap height; squeezed horizontally when wider than the box.
usage: banner6.py W H TEXT X0 Y0 X1 Y1 OUT.png [--cap 120] [--font F] [--stroke 7] [--shadow -8,8]"""
import sys
from PIL import Image, ImageDraw, ImageFont
W, H, T = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
x0, y0, x1, y1 = map(int, sys.argv[4:8]); out = sys.argv[8]
def opt(n, d): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
FP = opt("--font", "/tmp/claude-0/s/088234394265/scratchpad/fonts2/Anton-Regular.ttf"); SW = int(opt("--stroke", 7))
dx, dy = map(int, opt("--shadow", "-8,8").split(",")); CAP = int(opt("--cap", 120))
NAVY, CYAN = (14, 44, 60, 255), (38, 196, 232, 255)
size = 400
while size > 10:
    f = ImageFont.truetype(FP, size); ht = f.getbbox("H")
    if ht[3] - ht[1] <= CAP: break
    size -= 1
l, t, r, b = f.getbbox(T); P = SW + max(abs(dx), abs(dy)) + 4
lay = Image.new("RGBA", (r - l + 2 * P, b - t + 2 * P), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
X, Y = P - l + max(0, -dx), P - t - max(0, dy) + max(0, dy)
d.text((X + dx, Y + dy), T, font=f, fill=CYAN, stroke_width=SW, stroke_fill=NAVY)
d.text((X, Y), T, font=f, fill=(255, 255, 255, 255), stroke_width=SW, stroke_fill=NAVY)
lay = lay.crop(lay.getbbox())
bw = x1 - x0
if lay.width > bw: lay = lay.resize((bw, lay.height), Image.LANCZOS)
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cy = (y0 + y1) / 2
img.alpha_composite(lay, (int(x0 + (bw - lay.width) / 2), int(cy - lay.height / 2)))
img.save(out); print(out, size, lay.size)
