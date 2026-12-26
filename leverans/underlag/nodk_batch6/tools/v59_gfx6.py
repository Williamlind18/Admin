"""video59: Swedish graphics on the cleaned picture (no captions, no audio).
- red title banner (frames 0-147) in the original's box: 'Det ingen säljare / får berätta för dig'
- offer card (5859-5977): white, our Maskinrent box turning/zooming in like the original, teal pills
  'Köp 2 få 2 på köpet' (slides in 5863-5875, out 5963-5975) and '+ Fri frakt' (slides in 5927-5939)
- price graphic (6036-6125): '8 000 kr' red outline, red X from 6059, '250 kr' green outline from 6059,
  green ring drawn 6064-6073 and erased 6114-6124
- closing card (6318-end)
usage: v59_compose.py BASE OUT [--only a-b] [--png f1,f2 DIR]"""
import sys, os, math, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = '/tmp/claude-0/s/088234394265/scratchpad'; S = SP + '/nodk6'; FDIR = SP + '/fonts'
LANG = os.environ['LANG6']
TX = {'no': dict(b1='Det ingen selger', b2='får fortelle deg', t1='POV: Proffens rengjøringstips!', t2='Trygg for kjæledyr',
                 top='Kjøp 2 få 2 på kjøpet', bot='+ Fri frakt'),
      'da': dict(b1='Det ingen sælger', b2='må fortælle dig', t1='POV: Proffens rengøringstip!', t2='Sikker for kæledyr',
                 top='Køb 2 få 2 gratis', bot='+ Fri fragt')}[LANG]
W, H, FPS = 720, 1280, '24000/1001'
MXB = f'{FDIR}/Montserrat-ExtraBold.ttf'
LSB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
RED = (232, 0, 4); XRED = (233, 9, 54); GREEN = (29, 161, 16); TEAL = (68, 213, 226)


def F(path, size):
    return ImageFont.truetype(path, int(round(size)))


def comp(frame, layer, x, y):
    """alpha-composite RGBA PIL layer onto RGB numpy frame at (x, y)"""
    x, y = int(round(x)), int(round(y))
    L = np.asarray(layer).astype(np.float32)
    lx0, ly0, fx0, fy0 = max(0, -x), max(0, -y), max(0, x), max(0, y)
    w = min(W - fx0, L.shape[1] - lx0); h = min(H - fy0, L.shape[0] - ly0)
    if w <= 0 or h <= 0: return
    sub = L[ly0:ly0 + h, lx0:lx0 + w]; a = sub[:, :, 3:4] / 255.0
    reg = frame[fy0:fy0 + h, fx0:fx0 + w].astype(np.float32)
    frame[fy0:fy0 + h, fx0:fx0 + w] = (sub[:, :, :3] * a + reg * (1 - a)).round().clip(0, 255).astype(np.uint8)


# ---------------- banner
def make_banner():
    Z = 3
    im = Image.new('RGBA', (W * Z, H * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 118, 454, 601, 571
    d.rounded_rectangle([x0 * Z, y0 * Z, (x1 + 1) * Z, (y1 + 1) * Z], radius=7 * Z, fill=RED + (255,))
    lines = [TX['b1'], TX['b2']]
    size = 44
    while True:
        f = F(MXB, size * Z)
        if max(d.textlength(t, font=f) for t in lines) <= (x1 - x0 - 34) * Z: break
        size -= 1
    hb = f.getbbox('H'); cap = hb[3] - hb[1]
    for t, cy in zip(lines, (487.5, 539.5)):
        tw = d.textlength(t, font=f)
        d.text(((x0 + x1) / 2 * Z - tw / 2, cy * Z - cap / 2 - hb[1]), t, font=f, fill=(255, 255, 255, 255))
    print('banner font', size)
    return im.resize((W, H), Image.LANCZOS)


# ---------------- offer card
BOX = Image.open(f'{S}/ec/box_no_tight.png').convert('RGBA')
a = np.asarray(BOX).copy(); a[:, :, 3] = np.asarray(Image.fromarray(a[:, :, 3]).filter(ImageFilter.MinFilter(3)))
BOX = Image.fromarray(a)


def pill_img(text, size, pad_x, h):
    f = F(LSB, size)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d.textlength(text, font=f)
    w = int(round(tw + 2 * pad_x))
    im = Image.new('RGBA', (w, h), TEAL + (255,)); d = ImageDraw.Draw(im)
    hb = f.getbbox('H'); cap = hb[3] - hb[1]
    d.text((pad_x, h / 2 - cap / 2 - hb[1] + 1), text, font=f, fill=(255, 255, 255, 255))
    return im


def pill_size():
    """font size and padding so that 'Buy 2 Get 2 Free' gives the original's 449 x 77 pill"""
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    for s in range(30, 70):
        f = F(LSB, s)
        if d.textlength('Buy 2 Get 2 Free', font=f) > 400: break
    f = F(LSB, s); tw = d.textlength('Buy 2 Get 2 Free', font=f)
    return s, (449 - tw) / 2


PS, PAD = pill_size()
TOP = pill_img(TX['top'], PS, PAD, 78)
BOT = pill_img(TX['bot'], PS, PAD, 78)
TOP_IN = [315, 323, 339, 348, 359, 365, 373, 376, 380, 382, 385, 385, 387]          # bottom edge y, 5863..5875
TOP_OUT = [386, 385, 383, 381, 378, 373, 369, 361, 354, 341, 331, 315]              # 5964..5975
BOT_IN = [907, 916, 931, 941, 952, 958, 965, 969, 973, 975, 977, 978, 979]          # 5927..5939


def slide(frame, pill, clip_top, bottom):
    """pill whose bottom edge is at `bottom`, visible only below clip_top (slides out from behind a line)"""
    ph = pill.height
    y = bottom - ph + 1
    cut = max(0, clip_top - y)
    if cut >= ph: return
    comp(frame, pill.crop((0, cut, pill.width, ph)), (W - pill.width) / 2, y + cut)


def offer(frame, f):
    frame[:] = 255
    t = (f - 5861) / (5977 - 5861)
    side = 300 + (f - 5861) * 1.06
    ang = 12.5 - 13.5 * t
    alpha = min(1.0, max(0.0, (f - 5859.5) / 7.0))
    bh = side * 1.07; bw = bh * BOX.width / BOX.height
    b = BOX.resize((int(round(bw)), int(round(bh))), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        arr = np.asarray(b).copy(); arr[:, :, 3] = (arr[:, :, 3] * alpha).astype(np.uint8); b = Image.fromarray(arr)
    # soft shadow under the box
    sh = Image.new('RGBA', (b.width + 60, b.height + 60), (0, 0, 0, 0))
    sa = np.asarray(b)[:, :, 3]
    s_img = Image.new('L', sh.size, 0); s_img.paste(Image.fromarray((sa * 0.22).astype(np.uint8)), (30, 40))
    s_img = s_img.filter(ImageFilter.GaussianBlur(14))
    sh = Image.new('RGBA', sh.size, (0, 0, 0, 0)); sh.putalpha(s_img)
    cx, cy = 358, 641
    comp(frame, sh, cx - b.width / 2 - 30, cy - b.height / 2 - 30)
    comp(frame, b, cx - b.width / 2, cy - b.height / 2)
    if 5863 <= f <= 5975:
        if f <= 5875: bot = TOP_IN[f - 5863]
        elif f >= 5964: bot = TOP_OUT[f - 5964]
        else: bot = 387
        slide(frame, TOP, 310, bot)
    if f >= 5927:
        slide(frame, BOT, 902, BOT_IN[f - 5927] if f <= 5939 else 979)


# ---------------- price graphic
def outlined(text, size, stroke, col):
    f = F(MXB, size)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (x1 - x0 + 4, y1 - y0 + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - x0, 2 - y0), text, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=col + (255,))
    return im


def fit_price():
    for s in range(130, 40, -2):
        im = outlined('8 000 kr', s, 11, RED)
        if im.width <= 404: return im
P800 = fit_price()
P800_X, P800_Y = 58, 503.5 - P800.height / 2
G250 = outlined('250', 84, 10, GREEN)
GKR = outlined('kr', 56, 9, GREEN)


def xmark():
    Z = 3; w, h = P800.width + 30, P800.height + 30
    im = Image.new('RGBA', (w * Z, h * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def stroke(p0, p1, bend):
        pts = []
        for i in range(41):
            t = i / 40
            x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
            y += bend * math.sin(math.pi * t)
            pts.append((x * Z, y * Z))
        d.line(pts, fill=XRED + (255,), width=24 * Z, joint='curve')
        for p in (pts[0], pts[-1]):
            r = 12 * Z; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=XRED + (255,))
    stroke((0.20 * w, 0.22 * h), (0.86 * w, 0.84 * h), -10)
    stroke((0.16 * w, 0.86 * h), (0.84 * w, 0.20 * h), 8)
    return im.resize((w, h), Image.LANCZOS)
XM = xmark()
RC, RR, RW = (548.5, 651.0), 117.0, 11   # ring centre, radius to stroke centre, stroke width


def ring(frame, a0, a1):
    """green arc from angle a0 to a1 (degrees, 0 = bottom, increasing clockwise on screen)"""
    if a1 <= a0: return
    Z = 3; m = RR + RW
    im = Image.new('RGBA', (int(2 * m * Z) + 6, int(2 * m * Z) + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = im.width / 2
    # PIL angles: 0 = 3 o'clock, clockwise. Bottom = 90.
    d.arc([c - RR * Z - RW * Z / 2, c - RR * Z - RW * Z / 2, c + RR * Z + RW * Z / 2, c + RR * Z + RW * Z / 2],
          start=90 + a0, end=90 + a1, fill=GREEN + (255,), width=RW * Z)
    for ang in (a0, a1):
        r = math.radians(90 + ang); px, py = c + RR * Z * math.cos(r), c + RR * Z * math.sin(r)
        d.ellipse([px - RW * Z / 2, py - RW * Z / 2, px + RW * Z / 2, py + RW * Z / 2], fill=GREEN + (255,))
    im = im.resize((im.width // Z, im.height // Z), Image.LANCZOS)
    comp(frame, im, RC[0] - im.width / 2, RC[1] - im.height / 2)


def price(frame, f):
    comp(frame, P800, P800_X, P800_Y)
    if f >= 6059:
        comp(frame, XM, P800_X - 15, P800_Y - 15)
        gw = G250.width; top = 651 - (G250.height + GKR.height - 22) / 2
        comp(frame, G250, 549 - gw / 2, top)
        comp(frame, GKR, 549 - GKR.width / 2, top + G250.height - 22)
    if 6064 <= f <= 6124:
        a0, a1 = 0.0, 360.0
        if f <= 6073: a1 = 360.0 * (f - 6063) / 10
        if f >= 6114: a1 = 360.0 - 180.0 * min(1, (f - 6113) / 8)
        if f >= 6117: a0 = 180.0 * min(1, (f - 6116) / 8)
        ring(frame, a0, a1)


END = None
BANNER = make_banner()


# ---------------- POV title (frames 89-147): white bold italic with a black outline, the original's shield emoji
LSBI = '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'
SHIELD = Image.open(f'{S}/ec/shield.png').convert('RGBA')   # cut from the source title, placed at (169, 64)


def make_title():
    Z = 3
    im = Image.new('RGBA', (W * Z, 130 * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # size: the English line 1 'POV: Pro Cleaner Tip!' is 511 px wide (x 100-611) including the outline
    for s in range(40, 70):
        if d.textlength('POV: Pro Cleaner Tip!', font=F(LSBI, s * Z)) + 6 * Z > 511 * Z: break
    s -= 1
    l1, l2 = TX['t1'], TX['t2']
    while d.textlength(l1, font=F(LSBI, s * Z)) > 560 * Z: s -= 1
    f = F(LSBI, s * Z); hb = f.getbbox('P'); st = 3 * Z
    # line 1: cap top at y 14 (as the original), centred on x 356
    tw = d.textlength(l1, font=f)
    d.text((356 * Z - tw / 2, 14 * Z - hb[1]), l1, font=f, fill=(255, 255, 255, 255), stroke_width=st, stroke_fill=(0, 0, 0, 255))
    # line 2: shield + text centred on x 362, cap top at y 64
    sw = SHIELD.width * Z; gap = 16 * Z
    tw2 = d.textlength(l2, font=f)
    x0 = 362 * Z - (sw + gap + tw2) / 2
    d.text((x0 + sw + gap, 64 * Z - hb[1]), l2, font=f, fill=(255, 255, 255, 255), stroke_width=st, stroke_fill=(0, 0, 0, 255))
    out = im.resize((W, 130), Image.LANCZOS)
    out.alpha_composite(SHIELD, (int(round(x0 / Z)), 64))
    print('title font', s)
    return out
TITLE = make_title()


def apply(frame, f):
    if f <= 147: comp(frame, BANNER, 0, 0)
    if 89 <= f <= 147: comp(frame, TITLE, 0, 0)
    if 5859 <= f <= 5977: offer(frame, f)
    pass


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('base'); ap.add_argument('out')
    ap.add_argument('--png', default=None, help='comma list of frames to dump as PNG into OUT (a directory)')
    a = ap.parse_args()
    n = W * H * 3
    if a.png:
        os.makedirs(a.out, exist_ok=True)
        for f in [int(x) for x in a.png.split(',')]:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(f - 0.5) * 1001 / 24000:.4f}', '-i', a.base, '-frames:v', '1',
                                  '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            fr = np.frombuffer(raw, np.uint8)[:n].reshape(H, W, 3).copy(); apply(fr, f)
            Image.fromarray(fr).save(f'{a.out}/f{f}.png')
        sys.exit()
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS, '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', a.out], stdin=subprocess.PIPE)
    f = 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n: break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        apply(fr, f)
        enc.stdin.write(fr.tobytes()); f += 1
    enc.stdin.close(); enc.wait()
    print('frames', f)
