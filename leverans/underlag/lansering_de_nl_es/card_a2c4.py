#!/usr/bin/env python3
"""A2 C4 end card (product image + white pill with offer), same geometry as the Swedish card. usage: card_a2c4.py LANG"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = "/tmp/claude-0/s/088234394265/scratchpad/launch"; F = "/tmp/claude-0/s/088234394265/scratchpad/fonts"
TX = {"de": ("SALE", "Bis zu 50 % Rabatt"), "nl": ("UITVERKOOP", "Tot 50 % korting"), "es": ("REBAJAS", "Hasta un 50 % de descuento")}
lang = sys.argv[1]; t1, t2 = TX[lang]
CW, CH = 1080, 1332
img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
# product image box x250-827, y88-660
bx0, by0, bx1, by1 = 250, 88, 828, 662
prod = Image.open(f"{W}/brand/img/d5b792b8c990f3ce.png").convert("RGBA").resize((bx1 - bx0, by1 - by0), Image.LANCZOS)
m = Image.new("L", prod.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, prod.size[0] - 1, prod.size[1] - 1), 28, fill=255)
frame = Image.new("RGBA", (prod.size[0] + 8, prod.size[1] + 8), (0, 0, 0, 0))
ImageDraw.Draw(frame).rounded_rectangle((0, 0, frame.size[0] - 1, frame.size[1] - 1), 32, fill=(255, 255, 255, 255))
frame.paste(prod, (4, 4), m)
sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((bx0 - 4, by0 + 2, bx1 + 4, by1 + 10), 32, fill=(0, 0, 0, 70))
sh = sh.filter(ImageFilter.GaussianBlur(8)); img.alpha_composite(sh)
img.alpha_composite(frame, (bx0 - 4, by0 - 4))
# pill x178-901, y684-888
px0, py0, px1, py1 = 178, 684, 902, 889
sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((px0, py0 + 4, px1, py1 + 8), 44, fill=(0, 0, 0, 70))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
ImageDraw.Draw(img).rounded_rectangle((px0, py0, px1, py1), 44, fill=(255, 255, 255, 255))
d = ImageDraw.Draw(img)
def fit(text, font, cap_h, maxw, ref="H"):
    s = 100
    f = ImageFont.truetype(font, s); l, t, r, b = f.getbbox(ref); s = s * cap_h / (b - t)
    while True:
        f = ImageFont.truetype(font, int(s)); l, t, r, b = f.getbbox(text)
        if r - l <= maxw: return f
        s *= 0.97
f1 = fit(t1, f"{F}/Montserrat-ExtraBold.ttf", 72, 660)
f2 = fit(t2, f"{F}/Montserrat-Bold.ttf", 40, 680)
for f, t, cy in ((f1, t1, 752), (f2, t2, 836)):
    l, tt, r, b = f.getbbox(t); H0 = f.getbbox("H")
    x = (px0 + px1) / 2 - (l + r) / 2; y = cy - (H0[1] + H0[3]) / 2
    d.text((x, y), t, font=f, fill=(17, 17, 17, 255))
os.makedirs(f"{W}/rl/ov/A2C4", exist_ok=True)
out = f"{W}/rl/ov/A2C4/{lang}_card.png"; img.save(out)
sp = f"{W}/rl/ov/A2C4/spec.json"; spec = json.load(open(sp)) if os.path.exists(sp) else {"items": []}
spec["items"] = [i for i in spec["items"] if i.get("name") != f"{lang}_card"]
spec["items"].append({"kind": "png", "name": f"{lang}_card", "file": f"ov/A2C4/{lang}_card.png", "t0": 26.0, "t1": 31.0, "fade": 0.2})
json.dump(spec, open(sp, "w"), indent=1); print(out)
