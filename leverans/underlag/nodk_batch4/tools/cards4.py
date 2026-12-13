"""Batch-6 CTA cards (same layout as cards_no.py / cards_da.py) for NO and DA, 9:16 and 4:5, from the Nordvask product image.
usage: cards4.py CARDDIR FONT   (needs CARDDIR/p_nordvask.png and CARDDIR/p5.png; writes CARDDIR/<lang>/c916 and c45)"""
import sys, os
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance
D = sys.argv[1].rstrip('/') + '/'; FONT = sys.argv[2]
TXT = {'no': ('50 % RABATT', 'PENGENE TILBAKE I 30 DAGER', 'BESTILL NÅ'),
       'da': ('50 % RABAT', 'PENGENE TILBAGE I 30 DAGE', 'BESTIL NU')}
def build(lang, W2, H2, S, y, bcy, bsize, bpad, out):
    os.makedirs(D + out, exist_ok=True)
    badge_t, pill30, order = TXT[lang]
    def badge(d, text):
        f = ImageFont.truetype(FONT, bsize)
        l, t, r, b = d.textbbox((0, 0), text, font=f); w, h = r - l, b - t
        x0 = (W2 - w) // 2 - bpad[0]; y0 = bcy - h // 2 - bpad[1]
        d.rounded_rectangle([x0, y0, x0 + w + 2 * bpad[0], y0 + h + 2 * bpad[1]], radius=26 if H2 < 2000 else 28, fill='white')
        d.text(((W2 - w) // 2 - l, bcy - h // 2 - t), text, font=f, fill='black')
    def card(src, name, badge_text=None):
        im = Image.open(D + src).convert('RGB')
        bg = im.resize((H2, H2), Image.LANCZOS).crop(((H2 - W2) // 2, 0, (H2 - W2) // 2 + W2, H2)).filter(ImageFilter.GaussianBlur(40))
        bg = ImageEnhance.Brightness(bg).enhance(1.04)
        fg = im.resize((S, S), Image.LANCZOS)
        m = Image.new('L', fg.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=48 if S > 1200 else 40, fill=255)
        bg.paste(fg, ((W2 - S) // 2, y), m)
        if badge_text: badge(ImageDraw.Draw(bg), badge_text)
        bg.save(D + out + name)
    def pill(text, name, size):
        im = Image.new('RGBA', (W2 // 2, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT, size // 2); l, t, r, b = d.textbbox((0, 0), text, font=f); w, h = r - l, b - t
        x0 = (W2 // 2 - w) // 2 - 26; y0 = 100 - h // 2 - 16
        d.rounded_rectangle([x0, y0, x0 + w + 52, y0 + h + 32], radius=16, fill='white')
        d.text(((W2 // 2 - w) // 2 - l, 100 - h // 2 - t), text, font=f, fill='black'); im.save(D + out + name)
    card('p_nordvask.png', 'c1.png'); card('p5.png', 'c5.png')
    card('p_nordvask.png', 'c2.png', badge_t); card('p_nordvask.png', 'c4.png', badge_t)
    pill(pill30, 'pill_30.png', 60); pill(order, 'pill_order.png', 96)
for lang in TXT:
    build(lang, 1440, 2560, 1360, 300, 175, 124, (52, 30), f'{lang}/c916/')
    build(lang, 1440, 1824, 1000, 300, 190, 112, (48, 28), f'{lang}/c45/')
print('cards done')
