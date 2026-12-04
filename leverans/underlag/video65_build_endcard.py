"""Closing still for video65 (replaces Uproot's white end still from 360.44 s), same clean white style as the
original: NORRTVÄTT logo (asset, never redrawn), the Maskinrent product photo, a black KÖP 2 FÅ 2 pill,
+ FRI FRAKT, a light HANDLA NU pill, rating row and norrtvatt.se. Output: endcard.png 720x1280.
Everything sits inside the Meta 4:5 crop (y 190-1090)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = "/home/user/Admin"
LOGO = f"{REPO}/.claude/skills/norrtvatt-iterations/assets/norrtvatt_logo.png"
PROD = f"{REPO}/leverans/underlag/maskinrent_produktbild_sv.png"
W, H = 720, 1280
INK = (22, 28, 34)
F = {"xb": "fonts/Montserrat-ExtraBold.ttf", "b": "fonts/Montserrat-Bold.ttf", "bl": "fonts/Montserrat-Black.ttf"}
f = lambda k, s: ImageFont.truetype(F[k], s)

# background: off-white with a faint vignette, like the original's end still
yy, xx = np.mgrid[0:H, 0:W]
dist = np.hypot((xx - W / 2) / W, (yy - H * 0.48) / H)
v = 250 - 14 * np.clip(dist / 0.75, 0, 1) ** 2
img = Image.fromarray(np.dstack([v, v + 1, v + 2]).clip(0, 255).astype(np.uint8)).convert("RGBA")
d = ImageDraw.Draw(img)


def shadow(box, radius, blur=16, alpha=60, off=10):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((box[0], box[1] + off, box[2], box[3] + off), radius, fill=(20, 40, 60, alpha))
    return s.filter(ImageFilter.GaussianBlur(blur))


def centred(text, y, font, fill, x=W / 2):
    w = d.textlength(text, font=font)
    d.text((x - w / 2, y), text, font=font, fill=fill)


# logo (asset pasted as is)
logo = Image.open(LOGO).convert("RGBA")
lw = 400
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
img.alpha_composite(logo, ((W - lw) // 2, 210))

# product photo as a rounded card with a soft shadow
ps = 400
prod = Image.open(PROD).convert("RGBA").resize((ps, ps), Image.LANCZOS)
m = Image.new("L", (ps, ps), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, ps, ps), 28, fill=255)
px0, py0 = (W - ps) // 2, 298
img = Image.alpha_composite(img, shadow((px0, py0, px0 + ps, py0 + ps), 28))
img.paste(prod, (px0, py0), m)
d = ImageDraw.Draw(img)

# black offer pill
ft = f("xb", 46)
txt = "KÖP 2 FÅ 2"
tw = d.textlength(txt, font=ft)
by = 732
box = (W / 2 - tw / 2 - 46, by, W / 2 + tw / 2 + 46, by + 80)
d.rounded_rectangle(box, 18, fill=INK)
centred(txt, by + 13, ft, "white")
centred("+ FRI FRAKT", by + 98, f("xb", 36), INK)

# light HANDLA NU pill (the original's SHOP NOW)
hy = 904
hb = (W / 2 - 132, hy, W / 2 + 132, hy + 66)
d.rounded_rectangle(hb, 14, fill=(160, 222, 230))
centred("HANDLA NU", hy + 15, f("xb", 30), INK)

# trust row + domain
tr = "4,8/5 · 15 000+ nöjda kunder"
fr = f("b", 25)
tw = 5 * 30 + 8 + d.textlength(tr, font=fr)
sx = (W - tw) / 2
for i in range(5):
    cx, cy, r = sx + 13 + i * 30, 1004, 12
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5),
            cy - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(245, 180, 20))
d.text((sx + 5 * 30 + 8, 989), tr, font=fr, fill=INK)
centred("norrtvatt.se", 1032, f("xb", 38), INK)

img.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "endcard.png")
print("ok")
