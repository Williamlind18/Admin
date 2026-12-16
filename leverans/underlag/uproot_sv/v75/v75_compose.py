"""v75_compose.py: Swedish graphics on the cleaned video75 picture + Maskinrent boxes + our closing card.
usage: v75_compose.py OUT.mp4 [--frames a,b,...]   (with --frames: writes fr/comp_<n>.png only)"""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = '/tmp/claude-0/s/088234394265/scratchpad/'
V = S + 'v75/'; FX = S + 'fonts/Montserrat-ExtraBold.ttf'
W, H = 720, 1280; FPS = '30'; NCLEAN = 3850; NTOT = 3944
CY = (40, 235, 235); NAVY = (10, 30, 55); RED = (232, 28, 36); WHITE = (255, 255, 255)
def F(s): return ImageFont.truetype(FX, s)
def canvas(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def text_block(lines, cx, ytop, gap, fill, stroke, sw, shadow=None):
    """lines: [(text, size)]; centred at cx; returns RGBA canvas"""
    im = canvas(); d = ImageDraw.Draw(im); y = ytop
    if shadow:
        sh = canvas(); ds = ImageDraw.Draw(sh); yy = ytop
        for t, s in lines:
            f = F(s); b = ds.textbbox((0, 0), t, font=f, stroke_width=sw); w = b[2] - b[0]
            ds.text((cx - w / 2 - b[0] + 4, yy - b[1] + 5), t, font=f, fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
            yy += (f.getbbox('H')[3] - f.getbbox('H')[1]) + gap
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5)))
        d = ImageDraw.Draw(im)
    for t, s in lines:
        f = F(s); b = d.textbbox((0, 0), t, font=f, stroke_width=sw); w = b[2] - b[0]
        d.text((cx - w / 2 - b[0], y - b[1]), t, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
        y += (f.getbbox('H')[3] - f.getbbox('H')[1]) + gap
    return im
def glow(lines, cx, ytop, gap, col, core=(235, 255, 255, 255), rad=14):
    base = text_block(lines, cx, ytop, gap, col + (255,), col + (255,), 3)
    halo = base.filter(ImageFilter.GaussianBlur(rad))
    a = np.asarray(halo).copy(); a[..., 3] = np.clip(a[..., 3].astype(int) * 2, 0, 255).astype(np.uint8); halo = Image.fromarray(a)
    top = text_block(lines, cx, ytop, gap, core, col + (255,), 2)
    return Image.alpha_composite(Image.alpha_composite(canvas(), halo), top)
BOX = Image.open(S + 'prodimg/box_cut.png').convert('RGBA')
def box_at(cx, cy, h, rot=0):
    w = int(BOX.width * h / BOX.height); b = BOX.resize((w, h), Image.LANCZOS)
    if rot: b = b.rotate(rot, resample=Image.BICUBIC, expand=True)
    im = canvas(); im.paste(b, (int(cx - b.width / 2), int(cy - b.height / 2)), b); return im
# --- graphics ---
def g_split(): return box_at(555, 305, 205)
def g_1904():
    return text_block([('UPPFUNNET', 56), ('1904', 104)], 360, 262, 16, WHITE + (255,), (20, 20, 20, 255), 6, shadow=True)
def g_20():
    return text_block([('RENGÖR BARA', 46), ('20 %', 112)], 360, 262, 16, RED + (255,), (15, 15, 15, 255), 6, shadow=True)
def g_80():
    t = text_block([('KROSSAR DE ANDRA', 40), ('80 %', 104)], 360, 228, 14, CY + (255,), NAVY + (255,), 6, shadow=True)
    return Image.alpha_composite(box_at(355, 492, 185), t)
def g_amy(): return glow([('ALFA-', 70), ('AMYLAS', 84)], 362, 520, 16, (60, 170, 255))
def g_pro(): return glow([('PROTEAS', 86)], 368, 612, 0, (255, 70, 90), core=(255, 235, 235, 255))
def g_lip(): return glow([('LIPAS', 96)], 372, 602, 0, (60, 200, 255))
def g_badge(d):
    """green ring badge, diameter d"""
    d = float(d); z = 2; D = int(d * z); im = Image.new('RGBA', (D, D), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    G = (40, 235, 110)
    dr.ellipse((0, 0, D - 1, D - 1), fill=(5, 25, 15, 150))
    for k, wdt in ((0, int(D * 0.035)), (int(D * 0.09), int(D * 0.012))):
        dr.ellipse((k, k, D - 1 - k, D - 1 - k), outline=G + (255,), width=wdt)
    f1 = ImageFont.truetype(FX, int(D * 0.135)); f2 = ImageFont.truetype(FX, int(D * 0.112))
    lines = [('PASSAR', f1), ('ALLA', f1), ('TVÄTT-', f2), ('MASKINER', f2)]
    hs = [f.getbbox('H')[3] - f.getbbox('H')[1] for _, f in lines]; gap = int(D * 0.03)
    y = D / 2 - (sum(hs) + gap * 3) / 2
    for (t, f), h in zip(lines, hs):
        b = dr.textbbox((0, 0), t, font=f); w = b[2] - b[0]
        dr.text((D / 2 - w / 2 - b[0], y - b[1]), t, font=f, fill=G + (255,)); y += h + gap
    im = im.resize((int(d), int(d)), Image.LANCZOS)
    halo = im.filter(ImageFilter.GaussianBlur(max(2, d * 0.02)))
    return Image.alpha_composite(halo, im)
def g_days(): return text_block([('2 DAGAR', 46)], 178, 290, 0, RED + (255,), (15, 15, 15, 255), 5, shadow=True)
def g_months(): return text_block([('2 MÅNADER +', 46)], 540, 290, 0, CY + (255,), NAVY + (255,), 5, shadow=True)
def g_buy():
    b = Image.alpha_composite(box_at(290, 420, 230, 6), box_at(430, 430, 230, -6))
    t = glow([('KÖP 2', 92), ('FÅ 2 PÅ KÖPET', 62)], 360, 500, 18, (40, 235, 235), core=(225, 255, 255, 255), rad=12)
    return Image.alpha_composite(b, t)
def g_price():
    t = text_block([('CA 250 KR', 84), ('PER KARTONG', 40), ('+ FRI FRAKT', 44)], 360, 560, 16, CY + (255,), NAVY + (255,), 6, shadow=True)
    return t.rotate(-10, resample=Image.BICUBIC, center=(360, 650))
def g_30():
    im = canvas(); d = ImageDraw.Draw(im)
    top = text_block([('30 DAGARS', 80)], 360, 470, 0, CY + (255,), NAVY + (255,), 6, shadow=True)
    # dark ribbon with white text
    f = F(44); t = 'PENGARNA'; b = d.textbbox((0, 0), t, font=f); w = b[2] - b[0]
    x0, x1, y0, y1 = 360 - w / 2 - 40, 360 + w / 2 + 40, 572, 640
    d.polygon([(x0 - 26, y0), (x1 + 26, y0), (x1, (y0 + y1) / 2), (x1 + 26, y1), (x0 - 26, y1), (x0, (y0 + y1) / 2)], fill=(18, 22, 30, 245))
    d.text((360 - w / 2 - b[0], (y0 + y1) / 2 - (b[3] - b[1]) / 2 - b[1]), t, font=f, fill=WHITE)
    bot = text_block([('TILLBAKA', 62)], 360, 662, 0, CY + (255,), NAVY + (255,), 6, shadow=True)
    return Image.alpha_composite(Image.alpha_composite(top, im), bot)
G = [('split1', g_split(), 140, 199, 'pop'), ('split2', g_split(), 878, 1016, 'pop'), ('1904', g_1904(), 1116, 1194, 'pop'),
     ('p20', g_20(), 1396, 1467, 'pop'), ('p80', g_80(), 1469, 1601, 'pop'),
     ('amy', g_amy(), 2034, 2082, 'fade'), ('pro', g_pro(), 2135, 2192, 'fade'), ('lip', g_lip(), 2252, 2334, 'fade'),
     ('days', g_days(), 3068, 3193, 'pop'), ('months', g_months(), 3141, 3193, 'pop'), ('buy', g_buy(), 3244, 3299, 'pop'),
     ('price', g_price(), 3312, 3385, 'pop'), ('d30', g_30(), 3562, 3683, 'pop')]
for n, im, *_ in G: im.save(V + f'gfx/{n}.png')
EWG = {int(k): v for k, v in json.load(open(V + 'ewg_boxes.json')).items()}
ks = sorted(EWG)
def ewg_geom(f):
    win = [EWG[g] for g in range(f - 2, f + 3) if g in EWG]
    a = np.median(np.array(win), axis=0)
    d = (a[3] - a[1]) - 60; cy = (a[1] + a[3]) / 2; cx = a[0] + 30 + d / 2
    return cx, cy, d
g_badge(300).save(V + 'gfx/badge.png')
END = Image.open(V + 'gfx/endcard.png').convert('RGB').resize((W, H), Image.LANCZOS)
def tf(im, scale, alpha):
    if scale != 1.0:
        a = np.asarray(im); ys, xs = np.where(a[:, :, 3] > 0); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
        w, h = int(W * scale), int(H * scale); s = im.resize((w, h), Image.LANCZOS)
        out = canvas(); out.paste(s, (int(cx - cx * scale), int(cy - cy * scale)), s); im = out
    if alpha < 1.0:
        a = np.asarray(im).copy(); a[:, :, 3] = (a[:, :, 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    return im
def state(kind, f, a, b):
    k = f - a; r = b - f
    if kind == 'pop': s = min(1.0, 0.7 + 0.3 * k / 4) if k < 4 else 1.0; al = min(1.0, 0.4 + 0.6 * k / 3); return s, al
    if kind == 'fade': return 1.0, min(1.0, (k + 1) / 5, (r + 1) / 5)
    return 1.0, 1.0
only = None
if '--frames' in sys.argv: only = set(int(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(','))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', V + 'clean_0_3849.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
out = sys.argv[1]
enc = None if only else subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS, '-i', '-',
                                          '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for f in range(NTOT):
    if f < NCLEAN:
        b = dec.stdout.read(W * H * 3); fr = Image.frombytes('RGB', (W, H), b)
    else: fr = END.copy()
    if only is not None and f not in only:
        if f > max(only): break
        continue
    for n, im, a, bb, kind in G:
        if a <= f <= bb:
            s, al = state(kind, f, a, bb); o = tf(im, s, al); fr.paste(o, (0, 0), o)
    if f in EWG and 2552 <= f <= 2698:
        cx, cy, d = ewg_geom(f); k = f - 2552
        al = min(1.0, (k + 1) / 6, (2698 - f + 1) / 3)
        bd = g_badge(max(60, d * min(1.0, 0.6 + 0.4 * k / 8)))
        if al < 1: x = np.asarray(bd).copy(); x[..., 3] = (x[..., 3] * al).astype(np.uint8); bd = Image.fromarray(x)
        fr.paste(bd, (int(cx - bd.width / 2), int(cy - bd.height / 2)), bd)
    if only is not None: fr.save(V + f'fr/comp_{f}.png')
    else: enc.stdin.write(fr.tobytes())
if enc: enc.stdin.close(); enc.wait()
dec.terminate()
print('ok')
