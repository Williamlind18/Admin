#!/usr/bin/env python3
"""Offer image, closing still and headline/label PNGs for batch 11 C1 (1080x1920).
Style as the earlier Norrtvätt cards: light background, the store's own logo, product, black pill, offer, trust row."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S0 = '/tmp/claude-0/s/088234394265/scratchpad/'
OUT = "/tmp/claude-0/s/088234394265/scratchpad/b14/gfx/"
FD = S0 + 'fonts/Montserrat-%s.ttf'
LOGO = Image.open('/home/user/Admin/.claude/skills/norrtvatt-iterations/assets/norrtvatt_logo.png').convert('RGBA')
LOGO = LOGO.crop(LOGO.getbbox())
PROD = S0 + 'prodimg/p3.png'
Z = 2
W, H = 1080 * Z, 1920 * Z
BG = (244, 243, 240); INK = (17, 17, 17); GREEN = (0, 166, 90); STAR = (245, 171, 0); GREY = (120, 120, 120)

def F(w, px): return ImageFont.truetype(FD % w, round(px * Z))
def cap_h(f): return f.getbbox('HÄ')[3] - f.getbbox('H')[1]

def center_text(d, y, t, f, fill=INK):
    b = f.getbbox(t); d.text(((W - (b[2] - b[0])) / 2 - b[0], y - f.getbbox('H')[1]), t, font=f, fill=fill)
    return cap_h(f)

def logo(img, y, cap):
    w = round(cap * Z * 0.74 * LOGO.size[0] / LOGO.size[1]); h = round(w * LOGO.size[1] / LOGO.size[0])
    lg = LOGO.resize((w, h), Image.LANCZOS); img.alpha_composite(lg, ((W - w) // 2, int(y))); return h

def photo(img, y, side):
    side = round(side * Z)
    im = Image.open(PROD).convert('RGB').resize((side, side), Image.LANCZOS)
    m = Image.new('L', (side, side), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, side - 1, side - 1], radius=round(side * 0.06), fill=255)
    x = (W - side) // 2
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x, y + side * 0.03, x + side, y + side * 1.03], radius=side * 0.06, fill=(0, 0, 0, 60))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(side * 0.035))); img.paste(im, (x, int(y)), m)
    return side

def pill(img, y, text, size):
    d = ImageDraw.Draw(img); f = F('ExtraBold', size); b = f.getbbox(text); th = cap_h(f)
    ph = th + 2 * 0.55 * size * Z; pw = (b[2] - b[0]) + 2 * 0.8 * size * Z; x0 = (W - pw) / 2
    d.rounded_rectangle([x0, y, x0 + pw, y + ph], radius=ph * 0.28, fill=INK)
    d.text(((W - (b[2] - b[0])) / 2 - b[0], y + (ph - th) / 2 - f.getbbox('H')[1]), text, font=f, fill='white')
    return ph

def price(img, y, new, old, size):
    d = ImageDraw.Draw(img); fn = F('ExtraBold', size); fo = F('Bold', size * 0.46)
    wn = fn.getlength(new); wo = fo.getlength(old); gap = size * 0.35 * Z
    x = (W - (wn + gap + wo)) / 2; th = cap_h(fn)
    d.text((x, y - fn.getbbox('H')[1]), new, font=fn, fill=INK)
    xo = x + wn + gap; tho = cap_h(fo); yo = y + th - tho
    d.text((xo, yo - fo.getbbox('H')[1]), old, font=fo, fill=GREY)
    d.line([(xo - 4 * Z, yo + tho * 0.5), (xo + wo + 4 * Z, yo + tho * 0.5)], fill=(200, 30, 30), width=round(5 * Z))
    return th

def check(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN)
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill='white', width=max(2, round(r * 0.28)), joint='curve')

def checks_row(img, y, parts, size):
    d = ImageDraw.Draw(img); f = F('Bold', size); th = cap_h(f); r = size * 0.5 * Z; gap = size * 0.35 * Z; sep = size * 1.4 * Z
    widths = [2 * r + gap + f.getlength(p) for p in parts]; total = sum(widths) + sep * (len(parts) - 1)
    x = (W - total) / 2; cy = y + th / 2
    for i, p in enumerate(parts):
        check(d, x + r, cy, r); d.text((x + 2 * r + gap, y - f.getbbox('H')[1]), p, font=f, fill=INK); x += widths[i]
        if i < len(parts) - 1:
            d.line([(x + sep / 2, cy - th * 0.9), (x + sep / 2, cy + th * 0.9)], fill=(60, 60, 60), width=round(2 * Z)); x += sep
    return th

def star(d, cx, cy, r):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5),
            cy + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=STAR)

def rating(img, y, size, score='4,8/5', cust='15 000+ nöjda kunder'):
    d = ImageDraw.Draw(img); f = F('Bold', size); th = cap_h(f); r = size * 0.52 * Z; sg = size * 0.12 * Z
    gap = size * 0.4 * Z; sep = size * 1.4 * Z
    total = f.getlength(score) + gap + 5 * 2 * r + 4 * sg + sep + f.getlength(cust)
    x = (W - total) / 2; cy = y + th / 2
    d.text((x, y - f.getbbox('H')[1]), score, font=f, fill=INK); x += f.getlength(score) + gap
    for i in range(5): star(d, x + r, cy, r); x += 2 * r + sg
    x += sep / 2 - sg; d.line([(x, cy - th * 0.9), (x, cy + th * 0.9)], fill=(60, 60, 60), width=round(2 * Z)); x += sep / 2
    d.text((x, y - f.getbbox('H')[1]), cust, font=f, fill=INK)
    return th

def save(img, name):
    img.convert('RGB').resize((1080, 1920), Image.LANCZOS).save(OUT + name); print('wrote', name)

def offer():
    # caption band 1360-1530 (y 0.75 of 1920 = 1440) is kept free
    img = Image.new('RGBA', (W, H), BG + (255,)); y = 150 * Z
    y += logo(img, y, 64) + 46 * Z
    y += photo(img, y, 560) + 50 * Z
    y += pill(img, y, '2 PAKET  ·  40 % RABATT', 44) + 52 * Z
    y += price(img, y, '619 kr', '998 kr', 118) + 42 * Z
    d = ImageDraw.Draw(img); y += center_text(d, y, 'RÄCKER I 2 ÅR', F('ExtraBold', 52)) + 46 * Z
    print('offer content bottom', y / Z)
    center_text(d, 1585 * Z, '30 dagars pengarna tillbaka', F('Bold', 38))
    rating(img, 1660 * Z, 36)
    save(img, 'offer.png')

def endcard():
    img = Image.new('RGBA', (W, H), BG + (255,)); y = 230 * Z
    y += logo(img, y, 70) + 56 * Z
    y += photo(img, y, 640) + 60 * Z
    y += pill(img, y, '2 PAKET  ·  40 % RABATT', 48) + 56 * Z
    y += price(img, y, '619 kr', '998 kr', 110) + 60 * Z
    y += rating(img, y, 36) + 44 * Z
    y += checks_row(img, y, ['Räcker i 2 år', '30 dagars pengarna tillbaka'], 34) + 80 * Z
    d = ImageDraw.Draw(img); center_text(d, y, 'norrtvatt.se', F('Bold', 74))
    print('endcard bottom', (y + 74 * Z) / Z)
    save(img, 'endcard.png')

def label(name, lines, size=64, pad=(42, 26)):
    """White rounded box with black ExtraBold text, transparent PNG the size of the frame, centred at y=0.175 H."""
    f = F('ExtraBold', size); img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lh = cap_h(f); gap = lh * 0.42
    tw = max(f.getlength(l) for l in lines); bh = len(lines) * lh + (len(lines) - 1) * gap + 2 * pad[1] * Z
    bw = tw + 2 * pad[0] * Z; cy = 0.175 * H; x0 = (W - bw) / 2; y0 = cy - bh / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6 * Z, x0 + bw, y0 + bh + 6 * Z], radius=22 * Z, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * Z)))
    d = ImageDraw.Draw(img); d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=22 * Z, fill='white')
    y = y0 + pad[1] * Z
    for l in lines:
        center_text(d, y, l, f); y += lh + gap
    img.resize((1080, 1920), Image.LANCZOS).save(OUT + name); print('wrote', name)


BOX = Image.open(S0 + 'prodimg/box_cut.png').convert('RGBA')

def boxes4(img, y, h):
    """Four Maskinrent boxes, two at the back and two in front, centred, with a soft shadow. Returns the height used."""
    h = round(h * Z); hb = round(h * 0.78)
    def bx(hh): return BOX.resize((round(BOX.width * hh / BOX.height), hh), Image.LANCZOS)
    b1, b2 = bx(hb), bx(h); wb, wf = b1.width, b2.width; cx = W // 2
    top = y; yf = y + round(h * 0.22)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.ellipse([cx - wf * 1.05, yf + h * 0.90, cx + wf * 1.05, yf + h * 1.06], fill=(0, 0, 0, 60))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(h * 0.03)))
    for c in (cx - 0.50 * wb, cx + 0.50 * wb):
        img.alpha_composite(b1, (int(c - wb / 2), int(top)))
    for c in (cx - 0.40 * wf, cx + 0.40 * wf):
        img.alpha_composite(b2, (int(c - wf / 2), int(yf)))
    return (yf - top + h) / Z * Z

def big_line(img, y, text, size):
    d = ImageDraw.Draw(img); return center_text(d, y, text, F('ExtraBold', size))

def offer_k2f2(name='offer_k2f2.png'):
    img = Image.new('RGBA', (W, H), BG + (255,)); y = 140 * Z
    y += logo(img, y, 64) + 50 * Z
    y += boxes4(img, y, 400) + 40 * Z
    y += pill(img, y, 'KÖP 2  ·  FÅ 2 PÅ KÖPET', 46) + 50 * Z
    y += big_line(img, y, '4 PAKET 999 kr', 96) + 40 * Z
    d = ImageDraw.Draw(img); y += center_text(d, y, 'RUNT 250 KR/PAKET  ·  FRI FRAKT', F('ExtraBold', 40)) + 30 * Z
    print('offer content bottom', y / Z)
    center_text(d, 1585 * Z, '30 dagars pengarna tillbaka', F('Bold', 38))
    rating(img, 1660 * Z, 36)
    save(img, name)

def endcard_k2f2(name='endcard_k2f2.png'):
    img = Image.new('RGBA', (W, H), BG + (255,)); y = 200 * Z
    y += logo(img, y, 70) + 56 * Z
    y += boxes4(img, y, 440) + 50 * Z
    y += pill(img, y, 'KÖP 2  ·  FÅ 2 PÅ KÖPET', 48) + 56 * Z
    y += big_line(img, y, '4 PAKET 999 kr', 92) + 56 * Z
    y += rating(img, y, 36) + 44 * Z
    y += checks_row(img, y, ['Fri frakt', '30 dagars pengarna tillbaka'], 34) + 80 * Z
    d = ImageDraw.Draw(img); center_text(d, y, 'norrtvatt.se', F('Bold', 74))
    print('endcard bottom', (y + 74 * Z) / Z)
    save(img, name)

def offer_40(name='offer_40.png'):
    img = Image.new('RGBA', (W, H), BG + (255,)); y = 150 * Z
    y += logo(img, y, 64) + 46 * Z
    y += photo(img, y, 560) + 50 * Z
    y += pill(img, y, 'KÖP 2  ·  40 % RABATT', 46) + 52 * Z
    y += big_line(img, y, '2 PAKET 619 kr', 100) + 42 * Z
    d = ImageDraw.Draw(img); y += center_text(d, y, 'RUNT 300 KR/PAKET', F('ExtraBold', 46)) + 46 * Z
    print('offer content bottom', y / Z)
    center_text(d, 1585 * Z, '30 dagars pengarna tillbaka', F('Bold', 38))
    rating(img, 1660 * Z, 36)
    save(img, name)

def endcard_40(name='endcard_40.png'):
    img = Image.new('RGBA', (W, H), BG + (255,)); y = 230 * Z
    y += logo(img, y, 70) + 56 * Z
    y += photo(img, y, 640) + 60 * Z
    y += pill(img, y, 'KÖP 2  ·  40 % RABATT', 48) + 56 * Z
    y += big_line(img, y, '2 PAKET 619 kr', 92) + 60 * Z
    y += rating(img, y, 36) + 44 * Z
    y += checks_row(img, y, ['Runt 300 kr/paket', '30 dagars pengarna tillbaka'], 34) + 80 * Z
    d = ImageDraw.Draw(img); center_text(d, y, 'norrtvatt.se', F('Bold', 74))
    save(img, name)

if __name__ == '__main__':
    offer_k2f2(); endcard_k2f2(); offer_40(); endcard_40()
