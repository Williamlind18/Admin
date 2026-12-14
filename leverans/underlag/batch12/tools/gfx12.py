#!/usr/bin/env python3
"""Labels for B12 C1 (white rounded box, black Montserrat ExtraBold), same style as batch 11. Offer image copied from C1."""
import importlib.util, shutil
from PIL import Image, ImageDraw, ImageFilter
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g', S + 'c1/tools/gfx.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
OUT = S + 'b12c1/gfx/'
def label_at(name, lines, size, cyf=0.175, pad=(42, 26)):
    Z, W, H = g.Z, g.W, g.H
    f = g.F('ExtraBold', size); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lh = g.cap_h(f); gap = lh * 0.42
    tw = max(f.getlength(l) for l in lines); bh = len(lines) * lh + (len(lines) - 1) * gap + 2 * pad[1] * Z
    bw = tw + 2 * pad[0] * Z; cy = cyf * H; x0 = (W - bw) / 2; y0 = cy - bh / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6 * Z, x0 + bw, y0 + bh + 6 * Z], radius=22 * Z, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * Z)))
    d = ImageDraw.Draw(img); d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=22 * Z, fill='white')
    y = y0 + pad[1] * Z
    for l in lines:
        g.center_text(d, y, l, f); y += lh + gap
    img.resize((1080, 1920), Image.LANCZOS).save(OUT + name); print('wrote', name, int(bw / Z), 'px wide')
label_at('lab_hook_H1.png', ['JAG TVÄTTADE HUNDENS', 'FILTAR VARJE VECKA'], 62)
label_at('lab_hook_H2.png', ['HUR OFTA TVÄTTAR DU', 'HUNDENS SAKER?'], 66)
label_at('lab_tre_ar.png', ['TRE ÅRS TVÄTTAR'], 80)
label_at('lab_hink.png', ['UR EN MASKIN SOM', 'TORKADES UR VARJE VECKA'], 58)
for n, t in (('lab_amylas.png', 'ALFA-AMYLAS'), ('lab_proteas.png', 'PROTEAS'), ('lab_lipas.png', 'LIPAS')):
    label_at(n, [t], 84, cyf=0.42)
shutil.copy(S + 'c1/gfx/offer.png', OUT + 'offer.png')

def label_src(name, lines, size, src, src_size=34, cyf=0.175, pad=(42, 26)):
    """Like label_at, plus a small grey source line inside the box."""
    Z, W, H = g.Z, g.W, g.H
    f = g.F('ExtraBold', size); fs = g.F('Bold', src_size); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lh = g.cap_h(f); gap = lh * 0.42; sh_ = g.cap_h(fs)
    tw = max(max(f.getlength(l) for l in lines), fs.getlength(src))
    bh = len(lines) * lh + (len(lines) - 1) * gap + gap * 1.1 + sh_ + 2 * pad[1] * Z
    bw = tw + 2 * pad[0] * Z; cy = cyf * H; x0 = (W - bw) / 2; y0 = cy - bh / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6 * Z, x0 + bw, y0 + bh + 6 * Z], radius=22 * Z, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * Z)))
    d = ImageDraw.Draw(img); d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=22 * Z, fill='white')
    y = y0 + pad[1] * Z
    for l in lines:
        g.center_text(d, y, l, f); y += lh + gap
    g.center_text(d, y + gap * 0.1, src, fs, fill=(110, 110, 110))
    img.resize((1080, 1920), Image.LANCZOS).save(OUT + name); print('wrote', name, int(bw / Z), 'px wide')

label_src('lab_hook_H3.png', ['VAR TREDJE NY VALPÄGARE', 'ÄR ÖVER 60 ÅR'], 62, 'Källa: Agria, ägare till nyförsäkrade valpar, 2026')
