"""Closing still for video70 (replaces Uproot's workshop end card from frame 9786), in the original's style:
the same workshop backdrop (Uproot boxes, headline and SHOP NOW removed with LaMa, then softly blurred and darkened),
a cyan/white-italic KÖP 2 OCH FÅ / 40 % RABATT headline like BUY 2 GET 2 / FREE DEAL, the NORRTVÄTT logo (asset, never
redrawn) on a white pill, the Maskinrent product photo as a rounded card, a dark HANDLA NU pill with a cyan rim like
SHOP NOW, the rating row and norrtvatt.se. Everything sits inside the Meta 4:5 crop (y 190-1090).
Usage: video70_build_endcard.py END_FRAME.png OUT.png"""
import math, sys
import cv2, numpy as np, torch
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = "/home/user/Admin"
LOGO = f"{REPO}/.claude/skills/norrtvatt-iterations/assets/norrtvatt_logo.png"
PROD = f"{REPO}/leverans/underlag/maskinrent_produktbild_sv.png"
W, H = 720, 1280
F = {"xb": "fonts/Montserrat-ExtraBold.ttf", "b": "fonts/Montserrat-Bold.ttf", "bl": "fonts/Montserrat-Black.ttf"}
font = lambda k, s: ImageFont.truetype(F[k], s)

# --- backdrop: remove headline, pill and the Uproot boxes, then blur + darken ---------------------------------
src = np.asarray(Image.open(sys.argv[1]).convert("RGB")).copy()
mask = np.zeros((H, W), np.float32)
for x0, y0, x1, y1 in [(100, 200, 630, 392), (140, 930, 580, 1030), (45, 400, 662, 902)]:
    mask[y0:y1, x0:x1] = 1
torch.set_num_threads(2)
lama = torch.jit.load("../lama/big-lama.pt", map_location="cpu").eval()
with torch.no_grad():
    out = lama(torch.from_numpy(src).permute(2, 0, 1)[None].float() / 255, torch.from_numpy(mask)[None, None])
out = (out[0].permute(1, 2, 0).clamp(0, 1).numpy()[:H, :W] * 255)
bg = out * mask[..., None] + src * (1 - mask[..., None])
bg = cv2.GaussianBlur(bg.astype(np.uint8), (0, 0), 6).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.35 * np.clip(np.hypot((xx - W / 2) / W, (yy - H * 0.5) / H) / 0.7, 0, 1) ** 2
bg = (bg * 0.72 * vig[..., None]).clip(0, 255).astype(np.uint8)
Image.fromarray(bg).save("endcard70_bg.png")
img = Image.fromarray(bg).convert("RGBA")


def shadow_layer(box, radius, blur=18, alpha=150, off=12):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((box[0], box[1] + off, box[2], box[3] + off), radius, fill=(0, 0, 0, alpha))
    return s.filter(ImageFilter.GaussianBlur(blur))


def text_layer(text, fnt, top, grad, italic=False):
    """Centred line with a vertical gradient fill and a dark drop shadow (the original's headline look)."""
    tw = fnt.getlength(text)
    capt = fnt.getbbox("H")
    cap = capt[3] - capt[1]
    x, y = W / 2 - tw / 2, top - capt[1]
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((x, y), text, font=fnt, fill=255)
    if italic:   # Montserrat has no italic here: shear the glyph mask about the line's middle
        k = 0.2
        cy = top + cap / 2
        m = m.transform((W, H), Image.AFFINE, (1, k, -k * cy, 0, 1, 0), Image.BICUBIC)
    t = np.clip((np.arange(H)[:, None] - top) / cap, 0, 1)
    fill = np.zeros((H, W, 4), np.float32)
    for c in range(3):
        fill[..., c] = grad[0][c] + (grad[1][c] - grad[0][c]) * t
    fill[..., 3] = np.asarray(m, np.float32)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((5, 8, 14, 200), (3, 6), m)
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    lay.alpha_composite(Image.fromarray(fill.astype(np.uint8), "RGBA"))
    return lay


# --- logo on a white pill ---------------------------------------------------------------------------------------
logo = Image.open(LOGO).convert("RGBA")
lw = 300
logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
pw, ph, py = lw + 64, logo.height + 30, 198
pill = ((W - pw) // 2, py, (W + pw) // 2, py + ph)
img.alpha_composite(shadow_layer(pill, ph // 2, blur=10, alpha=120, off=6))
ImageDraw.Draw(img).rounded_rectangle(pill, ph // 2, fill=(255, 255, 255, 255))
img.alpha_composite(logo, ((W - lw) // 2, py + 15))

# --- headline like BUY 2 GET 2 / FREE DEAL ----------------------------------------------------------------------
CYAN = ((165, 250, 255), (20, 192, 230))
WHITE = ((255, 255, 255), (222, 216, 204))
hy = py + ph + 22
H1, H2 = "KÖP 2 OCH FÅ", "40 % RABATT"   # the offer (user, 2026-12-16); was KÖP 2 FÅ 2 / PÅ KÖPET
hs = 76
while max(font("bl", hs).getlength(H1), font("bl", hs).getlength(H2)) > 600: hs -= 1   # same size, inside 600 px
img.alpha_composite(text_layer(H1, font("bl", hs), hy, CYAN))
img.alpha_composite(text_layer(H2, font("bl", hs), hy + 74, WHITE, italic=True))

# --- product card -------------------------------------------------------------------------------------------------
ps = 392
cy0 = hy + 74 + 54 + 24
prod = Image.open(PROD).convert("RGBA").resize((ps, ps), Image.LANCZOS)
m = Image.new("L", (ps, ps), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, ps - 1, ps - 1), 26, fill=255)
px0 = (W - ps) // 2
img.alpha_composite(shadow_layer((px0, cy0, px0 + ps, cy0 + ps), 26, blur=22, alpha=170, off=14))
img.paste(prod, (px0, cy0), m)
d = ImageDraw.Draw(img)
d.rounded_rectangle((px0, cy0, px0 + ps - 1, cy0 + ps - 1), 26, outline=(255, 255, 255, 255), width=3)

# --- HANDLA NU pill like SHOP NOW (dark with a cyan rim) ------------------------------------------------------------
by = cy0 + ps + 30
bw, bh = 340, 70
b = ((W - bw) // 2, by, (W + bw) // 2, by + bh)
img.alpha_composite(shadow_layer(b, bh // 2, blur=10, alpha=140, off=6))
d = ImageDraw.Draw(img)
d.rounded_rectangle(b, bh // 2, fill=(26, 32, 38, 255), outline=(48, 206, 232, 255), width=4)
fb = font("xb", 31)
t = "HANDLA NU"
d.text((W / 2 - d.textlength(t, font=fb) / 2, by + bh / 2 - 1), t, font=fb, fill="white", anchor="lm")

# --- rating row + domain ------------------------------------------------------------------------------------------
tr = "4,8/5 · 15 000+ nöjda kunder"
fr = font("b", 25)
ty = by + bh + 26
tw = 5 * 29 + 10 + d.textlength(tr, font=fr)
sx = (W - tw) / 2
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for i in range(5):
    cx, cy, r = sx + 12 + i * 29, ty + 15, 12
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5),
            cy - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    ds.polygon([(x + 2, y + 3) for x, y in pts], fill=(0, 0, 0, 200))
    d.polygon(pts, fill=(250, 190, 30, 255))
fd = font("xb", 40)
dom = "norrtvatt.se"
ds.text((sx + 5 * 29 + 10 + 2, ty + 3), tr, font=fr, fill=(0, 0, 0, 220))
ds.text((W / 2 - d.textlength(dom, font=fd) / 2 + 2, ty + 44 + 3), dom, font=fd, fill=(0, 0, 0, 220))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(img)
for i in range(5):
    cx, cy, r = sx + 12 + i * 29, ty + 15, 12
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5),
            cy - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(250, 190, 30, 255))
d.text((sx + 5 * 29 + 10, ty), tr, font=fr, fill="white")
d.text((W / 2 - d.textlength(dom, font=fd) / 2, ty + 44), dom, font=fd, fill="white")
print("bottom of text block:", ty + 44 + 48)
img.convert("RGB").save(sys.argv[2] if len(sys.argv) > 2 else "endcard70.png")
print("ok")
