#!/usr/bin/env python3
"""Labels, offer image and closing still for batch 15 (white rounded box, black Montserrat ExtraBold, as batch 11-14).
C4 is 4:5 (1080x1368): its labels are drawn on 1080x1920 and cropped to the middle 1368 rows, and the offer image and
closing still are scaled to fit the height and padded with the card's own background colour."""
import importlib.util, os
from PIL import Image, ImageDraw, ImageFilter
S = '/tmp/claude-0/s/088234394265/scratchpad/b15/'
spec = importlib.util.spec_from_file_location('g', S + 'tools/gfx14base.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
H45 = 1368; TOP = (1920 - H45) // 2
def label_at(path, lines, size, cyf=0.175, pad=(42, 26), h45=False):
    Z, W, H = g.Z, g.W, g.H
    if h45: cyf = (cyf * H45 + TOP) / 1920
    f = g.F('ExtraBold', size); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lh = g.cap_h(f); gap = lh * 0.42
    tw = max(f.getlength(l) for l in lines); bh = len(lines) * lh + (len(lines) - 1) * gap + 2 * pad[1] * Z
    bw = tw + 2 * pad[0] * Z; cy = cyf * H; x0 = (W - bw) / 2; y0 = cy - bh / 2
    assert bw < W * 0.92, (lines, bw / Z)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6 * Z, x0 + bw, y0 + bh + 6 * Z], radius=22 * Z, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * Z)))
    d = ImageDraw.Draw(img); d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=22 * Z, fill='white')
    y = y0 + pad[1] * Z
    for l in lines:
        g.center_text(d, y, l, f); y += lh + gap
    out = img.resize((1080, 1920), Image.LANCZOS)
    if h45: out = out.crop((0, TOP, 1080, TOP + H45))
    out.save(path); print('wrote', os.path.basename(path), int(bw / Z), 'px')
def card(src, dst, h45):
    im = Image.open(src).convert('RGB')
    if h45:
        s = im.resize((round(1080 * H45 / 1920), H45), Image.LANCZOS); bg = Image.new('RGB', (1080, H45), im.getpixel((5, 5)))
        bg.paste(s, ((1080 - s.width) // 2, 0)); im = bg
    im.save(dst)
ENZ = [('lab_amylas.png', ['ALFA-AMYLAS']), ('lab_proteas.png', ['PROTEAS']), ('lab_lipas.png', ['LIPAS'])]
SPEC = {
 'c1': [('lab_hook_H1.png', ['1 REN MASKIN', 'PÅ 25 ÅR'], 74), ('lab_hook_H2.png', ['ÄTTIKA ELLER', 'BUTIKENS TABLETTER?'], 62),
        ('lab_hook_H3.png', ['VARANNAN VECKA', 'MOT 1 TABLETT I MÅNADEN'], 54), ('lab_rep.png', ['REPARATÖR I 25 ÅR'], 70),
        ('lab_svart.png', ['FÖRSTA TVÄTTEN'], 70)],
 'c2': [('lab_hook_H1.png', ['HON SATT LÄNGST', 'BORT PÅ MÖTENA'], 70), ('lab_hook_H2.png', ['DINA KOLLEGOR', 'KÄNNER DET'], 74),
        ('lab_hook_H3.png', ['NÅGON ANNAN', 'HAR KÄNT DEN'], 74), ('lab_rep.png', ['REPARATÖR I 19 ÅR'], 70),
        ('lab_nasa.png', ['NÄSAN VÄNJER SIG'], 70)],
 'c3': [('lab_hook_H1.png', ['BARNENS SÄNGKLÄDER', 'LUKTADE HUND'], 64), ('lab_hook_H2.png', ['SMÅBARN OCH HUND', 'I SAMMA HUS?'], 66),
        ('lab_hook_H3.png', ['HON HADE', 'TESTAT ALLT'], 74), ('lab_danny.png', ['DANNY, TEKNIKER', 'I 19 ÅR'], 64),
        ('lab_hink.png', ['UR EN MASKIN SOM', 'RENGJORDES VARJE MÅNAD'], 54)],
 'c4': [('lab_hook_H1.png', ['NY TVÄTTMASKIN', 'FÖR 8 000 KR?'], 70), ('lab_hook_H2.png', ['INGET FEL.', 'DE LUKTADE BARA.'], 70),
        ('lab_hook_H3.png', ['INNAN DU BYTER', 'TVÄTTMASKIN'], 72), ('lab_tek.png', ['TEKNIKER I 19 ÅR'], 70),
        ('lab_hink.png', ['FYRA ÅRS BELÄGGNING'], 64)],
 'c5': [('lab_hook_H1.png', ['”JAG HAR JU BARA', 'TVÅ INNEKATTER”'], 68), ('lab_hook_H2.png', ['HAR DU KATT?'], 80),
        ('lab_hook_H3.png', ['KATTHEM SER LIKADANA UT', 'BAKOM PANELEN'], 56), ('lab_tek.png', ['TEKNIKER I 19 ÅR'], 70),
        ('lab_hink.png', ['TRE ÅRS BELÄGGNING'], 66)],
}
for c, items in SPEC.items():
    h45 = c == 'c4'; out = f'{S}{c}/gfx/'; os.makedirs(out, exist_ok=True)
    for n, lines, size in items: label_at(out + n, lines, size, h45=h45)
    for n, lines in ENZ: label_at(out + n, lines, 78, cyf=0.42, h45=h45)
    card(S + 'gfxbase/offer_k2f2.png', out + 'offer.png', h45); card(S + 'gfxbase/endcard_k2f2.png', out + 'endcard.png', h45)
