"""CTA cards for 13-15 (b6 C1 Ägaren H1-H3, 720x1280), measured on the Swedish ending: product square (11,134) 698 px,
badge pill (106,34)-(613,111), BESTÄLL NU pill (176,1022)-(543,1100), 30-day pill over footage (62,83)-(657,138).
Uses the Nordvask product image (assets/p_no.png) for every card, as DK/NO batch 2 did.
usage: cards13.py LANG  -> cards/b6c1_{c1,c2,c4,pill30}_LANG.png"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
L = sys.argv[1]
FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
W, H = 720, 1280
T = {"no": dict(rab="50 % RABATT", order="BESTILL NÅ", d30="30 DAGERS PENGENE TILBAKE"),
     "da": dict(rab="50 % RABAT", order="BESTIL NU", d30="30 DAGES PENGENE TILBAGE")}[L]
def fit(text, box, h_text):
    x0, y0, x1, y1 = box; s = 10
    while True:
        f = ImageFont.truetype(FONT, s + 1); b = f.getbbox(text)
        if (b[3] - b[1]) > h_text or (b[2] - b[0]) > (x1 - x0) - 40: break
        s += 1
    return ImageFont.truetype(FONT, s)
def pill(d, box, text, h_text, r):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), radius=r, fill="white")
    f = fit(text, box, h_text); b = f.getbbox(text)
    d.text(((x0 + x1) / 2 - (b[2] - b[0]) / 2 - b[0], (y0 + y1) / 2 - (b[3] - b[1]) / 2 - b[1]), text, font=f, fill="black")
src = Image.open("assets/p_no.png").convert("RGB")
def card(badge=False, order=False):
    bg = src.resize((H, H), Image.LANCZOS).crop(((H - W) // 2, 0, (H - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(1.04)
    S = 698; fg = src.resize((S, S), Image.LANCZOS)
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, S - 1, S - 1), radius=22, fill=255)
    bg.paste(fg, (11, 134), m); d = ImageDraw.Draw(bg)
    if badge: pill(d, (106, 34, 613, 111), T["rab"], 46, 16)
    if order: pill(d, (176, 1022, 543, 1100), T["order"], 48, 16)
    return bg
card().save(f"cards/b6c1_c1_{L}.png")
card(badge=True).save(f"cards/b6c1_c2_{L}.png")
card(badge=True, order=True).save(f"cards/b6c1_c4_{L}.png")
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pill(ImageDraw.Draw(im), (62, 83, 657, 138), T["d30"], 30, 14); im.save(f"cards/b6c1_pill30_{L}.png")
print("cards13", L)
