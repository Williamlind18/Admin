"""Closing still for the NO/DA Cooper ad (b9.1 C5, video65), laid out like the Swedish one (video65_build_endcard.py):
wordmark, product in a rounded white card, black offer pill, + free shipping, light button, rating row (+ domain in DA).
The NORDVASK wordmark and the Nordvask box are taken from the batch 6 closing card (white background), never redrawn.
usage: cooper_endcard7.py B6_END.png LANG OUT.png"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, L, OUT = sys.argv[1:4]
FD = "/tmp/claude-0/s/088234394265/scratchpad"
F = {"xb": f"{FD}/fonts/Montserrat-ExtraBold.ttf", "b": f"{FD}/fonts/Montserrat-Bold.ttf"}
f = lambda k, s: ImageFont.truetype(F[k], s)
W, H = 720, 1280
INK = (22, 28, 34)
T = {"no": dict(pill="KJØP 2 FÅ 2", frakt="+ GRATIS FRAKT", btn="KJØP NÅ", rating="4,8/5 · 15 000+ fornøyde kunder", dom=None),
     "da": dict(pill="KØB 2 FÅ 2", frakt="+ FRI FRAGT", btn="KØB NU", rating="4,8/5 · 15.000+ tilfredse kunder", dom="shopnordvask.dk")}[L]
DY = 0 if T["dom"] else 24          # no domain line in NO: move the stack down to keep it centred

src = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
# wordmark: black ink on white -> alpha
wm = src[255:315, 160:562]
a = np.clip((250 - wm.mean(2)) / 230, 0, 1)
word = Image.fromarray(np.dstack([np.zeros_like(a), np.zeros_like(a), np.zeros_like(a), a * 255]).astype(np.uint8)).convert("RGBA")
# product box (with its own soft shadow) on white
box = Image.fromarray(src[340:850, 132:590].astype(np.uint8))

yy, xx = np.mgrid[0:H, 0:W]
dist = np.hypot((xx - W / 2) / W, (yy - H * 0.48) / H)
v = 250 - 14 * np.clip(dist / 0.75, 0, 1) ** 2
img = Image.fromarray(np.dstack([v, v + 1, v + 2]).clip(0, 255).astype(np.uint8)).convert("RGBA")


def shadow(bx, radius, blur=16, alpha=60, off=10):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((bx[0], bx[1] + off, bx[2], bx[3] + off), radius, fill=(20, 40, 60, alpha))
    return s.filter(ImageFilter.GaussianBlur(blur))


# wordmark at the Swedish wordmark's size and place (cap height ~44 px, centred, top ~218)
ww = 380
word = word.resize((ww, int(word.height * ww / word.width)), Image.LANCZOS)
img.alpha_composite(word, ((W - ww) // 2, 208 + DY))

# product card 400x400 like the Swedish photo card, box fitted inside on white
ps, py0 = 400, 298 + DY
px0 = (W - ps) // 2
card = Image.new("RGB", (ps, ps), (255, 255, 255))
bh = 372
bw = int(box.width * bh / box.height)
card.paste(box.resize((bw, bh), Image.LANCZOS), ((ps - bw) // 2, (ps - bh) // 2 + 4))
m = Image.new("L", (ps, ps), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, ps, ps), 28, fill=255)
img = Image.alpha_composite(img, shadow((px0, py0, px0 + ps, py0 + ps), 28))
img.paste(card, (px0, py0), m)
d = ImageDraw.Draw(img)


def centred(text, y, font, fill):
    w = d.textlength(text, font=font)
    d.text((W / 2 - w / 2, y), text, font=font, fill=fill)


ft = f("xb", 46)
tw = d.textlength(T["pill"], font=ft)
by = 732 + DY
d.rounded_rectangle((W / 2 - tw / 2 - 46, by, W / 2 + tw / 2 + 46, by + 80), 18, fill=INK)
centred(T["pill"], by + 13, ft, "white")
centred(T["frakt"], by + 98, f("xb", 36), INK)

hy = 904 + DY
fb = f("xb", 30)
bw2 = max(264, d.textlength(T["btn"], font=fb) + 90)
d.rounded_rectangle((W / 2 - bw2 / 2, hy, W / 2 + bw2 / 2, hy + 66), 14, fill=(160, 222, 230))
centred(T["btn"], hy + 15, fb, INK)

fr = f("b", 25)
tw = 5 * 30 + 8 + d.textlength(T["rating"], font=fr)
sx = (W - tw) / 2
for i in range(5):
    cx, cy, r = sx + 13 + i * 30, 1004 + DY, 12
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5),
            cy - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(245, 180, 20))
d.text((sx + 5 * 30 + 8, 989 + DY), T["rating"], font=fr, fill=INK)
if T["dom"]:
    centred(T["dom"], 1032, f("xb", 38), INK)
img.convert("RGB").save(OUT)
print("ok", OUT)
