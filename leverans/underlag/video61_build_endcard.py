"""Closing still for video61 in the style of Uproot's end card (light blurred blue background, floating spheres,
logo, product, dark SHOP NOW pill) with the NORRTVÄTT logo (asset, unchanged), the Maskinrent product photo,
HANDLA NU, the offer, rating, customers and norrtvatt.se. Output endcard.png 720x1280."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = '/home/user/Admin'
LOGO = f'{REPO}/.claude/skills/norrtvatt-iterations/assets/norrtvatt_logo.png'
PROD = f'{REPO}/leverans/underlag/maskinrent_produktbild_sv.png'
W, H = 720, 1280
NAVY = (36, 52, 74)
f = lambda k, s: ImageFont.truetype({'mx': 'fonts/Montserrat-ExtraBold.ttf', 'mb': 'fonts2/Montserrat-Bold.ttf'}[k], s)

# background: a frame of the footage, heavily blurred and tinted light blue (like the original)
bg = Image.open(sys.argv[1]).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(28))
tint = Image.new('RGB', (W, H), (186, 212, 240))
bg = Image.blend(bg, tint, 0.8)
grad = np.linspace(0, 1, H)[:, None, None]
arr = np.asarray(bg).astype(np.float32) * (1.06 - 0.16 * grad)
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')

# floating soft spheres
random.seed(3)
sph = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for cx, cy, r, blur in [(660, 60, 70, 3), (650, 590, 38, 2), (590, 1170, 60, 3), (70, 1060, 26, 2)]:
    pad = 12
    s = Image.new('RGBA', (2 * r + 2 * pad, 2 * r + 2 * pad), (0, 0, 0, 0))
    px = s.load()
    for y in range(2 * r):
        for x in range(2 * r):
            dx, dy = (x - r) / r, (y - r) / r
            d = dx * dx + dy * dy
            if d <= 1:
                shade = 0.55 + 0.45 * max(0, 1 - math.hypot(dx + 0.35, dy + 0.35))
                v = int(118 + 92 * shade)
                px[x + pad, y + pad] = (v, v, min(255, v + 10), 235)
    sph.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (cx - r - pad, cy - r - pad))
img.alpha_composite(sph)
d = ImageDraw.Draw(img)

# logo (asset pasted as is)
logo = Image.open(LOGO).convert('RGBA')
lw = 430
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
img.alpha_composite(logo, ((W - lw) // 2, 232))

# product photo, rounded with a soft shadow
ps = 450
prod = Image.open(PROD).convert('RGBA').resize((ps, ps), Image.LANCZOS)
m = Image.new('L', (ps, ps), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, ps, ps), 26, fill=255)
px0, py0 = (W - ps) // 2, 340
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((px0 + 4, py0 + 14, px0 + ps + 4, py0 + ps + 14), 30, fill=(20, 40, 70, 110))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
img.paste(prod, (px0, py0), m)
d = ImageDraw.Draw(img)

def centred(text, y, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)

# HANDLA NU pill
bw, bh, by = 320, 88, 838
d.rounded_rectangle(((W - bw) // 2, by, (W + bw) // 2, by + bh), 22, fill=NAVY)
centred('HANDLA NU', by + 20, f('mx', 42), 'white')

# offer + trust + domain
centred('KÖP 2 FÅ 2 · FRI FRAKT', 958, f('mx', 36), NAVY)
tr = '4,8/5 · 15 000+ nöjda kunder'
ft = f('mb', 27)
tw = 5 * 32 + 8 + d.textlength(tr, font=ft)
sx = (W - tw) / 2
for i in range(5):
    cx, cy, r = sx + 14 + i * 32, 1027, 13
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5),
            cy - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(245, 180, 20))
d.text((sx + 5 * 32 + 8, 1011), tr, font=ft, fill=NAVY)
centred('norrtvatt.se', 1068, f('mx', 40), NAVY)
img.convert('RGB').save('endcard.png')
print('ok')
