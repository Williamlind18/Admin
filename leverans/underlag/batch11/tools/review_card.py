import importlib.util
from PIL import Image, ImageDraw, ImageFilter
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g', S + 'c1/tools/gfx.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
Z = g.Z; W, H = g.W, g.H
img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
cw, pad = 900 * Z, 56 * Z
ft = g.F('ExtraBold', 50); fb = g.F('Bold', 38); fn = g.F('Bold', 34)
def wrap(t, f, w):
    out, cur = [], ''
    for word in t.split():
        nxt = (cur + ' ' + word).strip()
        if f.getlength(nxt) <= w: cur = nxt
        else: out.append(cur); cur = word
    return out + [cur]
title = wrap('Var skeptisk men blev positivt överraskad', ft, cw - 2 * pad)
body = wrap('”Trodde helt ärligt inte att en liten tablett skulle göra någon större skillnad. … Tvätten känns mycket fräschare nu.”', fb, cw - 2 * pad)
lt, lb = g.cap_h(ft) * 1.45, g.cap_h(fb) * 1.62
ch = pad + 44 * Z + 34 * Z + len(title) * lt + 46 * Z + len(body) * lb + 30 * Z + g.cap_h(fn) + pad
x0 = (W - cw) / 2; y0 = 0.36 * H - ch / 2
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 10 * Z, x0 + cw, y0 + ch + 10 * Z], radius=34 * Z, fill=(0, 0, 0, 90))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16 * Z)))
d = ImageDraw.Draw(img); d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=34 * Z, fill='white')
y = y0 + pad; r = 22 * Z; x = x0 + pad
for i in range(5): g.star(d, x + r, y + r, r); x += 2 * r + 8 * Z
y += 44 * Z + 34 * Z
for l in title: d.text((x0 + pad, y - ft.getbbox('H')[1]), l, font=ft, fill=g.INK); y += lt
y += 46 * Z - (lt - g.cap_h(ft))
for l in body: d.text((x0 + pad, y - fb.getbbox('H')[1]), l, font=fb, fill=(60, 60, 60)); y += lb
y += 30 * Z - (lb - g.cap_h(fb))
rc = g.cap_h(fn) * 0.62; g.check(d, x0 + pad + rc, y + g.cap_h(fn) / 2, rc)
d.text((x0 + pad + 2 * rc + 14 * Z, y - fn.getbbox('H')[1]), 'Leif M.  ·  Verifierad kund på norrtvatt.se', font=fn, fill=g.INK)
img.resize((1080, 1920), Image.LANCZOS).save(S + 'c5/gfx/review.png'); print('ok', round(y0 / Z), round((y0 + ch) / Z))
