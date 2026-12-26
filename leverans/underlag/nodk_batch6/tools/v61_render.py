"""Composite the Swedish version of video61 on the cleaned footage.
Inputs (cwd = work dir): clean2.mp4 (0-47 s, text removed), mix_final.wav, fonts2/*, fonts/Montserrat-ExtraBold.ttf,
endcard.png (720x1280). Output: final_noaudio.mp4 -> final.mp4 (with audio).
Text blocks: typewriter reveal like the original, white text with a green glow, accent colours as in the original."""
import json, math, sys, os
LANG = sys.argv[1]
S0 = '/tmp/claude-0/s/088234394265/scratchpad/'
import numpy as np, cv2, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FPS = 24000 / 1001
DUR = 51.177
F = {
    'xb': S0 + 'fonts2/BSC-ExtraBold.ttf', 'sb': S0 + 'fonts2/BSC-SemiBold.ttf', 'rg': S0 + 'fonts2/BSC-Regular.ttf',
    'mx': S0 + 'fonts/Montserrat-ExtraBold.ttf', 'mb': S0 + 'fonts2/Montserrat-Black.ttf', 'mbo': S0 + 'fonts2/Montserrat-Bold.ttf',
}
_fc = {}
def font(k, s):
    if (k, s) not in _fc:
        _fc[(k, s)] = ImageFont.truetype(F[k], s)
    return _fc[(k, s)]

WHITE, RED, CYAN, YEL = (255, 255, 255), (232, 28, 24), (70, 226, 226), (240, 236, 30)
GREEN = (40, 220, 120)

# ---------- text blocks ----------
# line: dict(runs=[(text, fontkey, size, colour)], x=left or None (centre), y=centre y)
def L(runs, y, x=None, maxw=650):
    return dict(runs=runs, y=y, x=x, maxw=maxw)

TX = {
 'no': dict(b1=('DETTE ER 6 MÅNEDERS', 'BELEGG I EN ', 'DYREEIERS', 'VASKEMASKIN.'), b2=('SÅ LANGT', 'KOMMER DU MED ', 'EDDIK.'),
            b3=('SÅ LANGT', 'KOMMER DU MED', 'BUTIKKENS TABLETTER.'), b4=('OG DETTE', 'FÅR DU BORT', 'MED ', 'ÉN KJØRING MASKINREN.'),
            b5=('Og i DETTE slipper du', 'å vaske klærne dine.'), b6=('Slutt å nøye deg med', 'KLÆR SOM LUKTER INNESTENGT.'),
            before='FØR', after='ETTER', frakt='FRI FRAKT!', dager='30 dagers', gar='pengene-tilbake-garanti',
            box1='AKKURAT NÅ HAR VI BEGRENSET SALG', box2='KJØP 2 PAKKER, FÅ 2 PÅ KJØPET.'),
 'da': dict(b1=('DET HER ER 6 MÅNEDERS', 'BELÆGNING I EN ', 'DYREEJERS', 'VASKEMASKINE.'), b2=('SÅ LANGT', 'KOMMER DU MED ', 'EDDIKE.'),
            b3=('SÅ LANGT', 'KOMMER DU MED', 'BUTIKKENS TABLETTER.'), b4=('OG DET HER', 'FÅR DU VÆK', 'MED ', 'ÉN KØRSEL MASKINREN.'),
            b5=('Og i DET HER slipper du', 'at vaske dit tøj.'), b6=('Slut med at nøjes med', 'TØJ DER LUGTER INDELUKKET.'),
            before='FØR', after='EFTER', frakt='FRI FRAGT!', dager='30 dages', gar='pengene-tilbage-garanti',
            box1='LIGE NU HAR VI BEGRÆNSET UDSALG', box2='KØB 2 PAKKER, FÅ 2 GRATIS.'),
}[LANG]
b1, b2, b3, b4, b5, b6 = TX['b1'], TX['b2'], TX['b3'], TX['b4'], TX['b5'], TX['b6']
BLOCKS = [
    dict(t0=6.25, t1=10.95, typ=0.75, glow=GREEN, lines=[
        L([(b1[0], 'xb', 66, WHITE)], 822, x=60),
        L([(b1[1], 'rg', 44, WHITE), (b1[2], 'xb', 44, RED)], 872, x=60),
        L([(b1[3], 'sb', 54, WHITE)], 920, x=60)]),
    dict(t0=11.0, t1=15.62, typ=0.75, glow=GREEN, lines=[
        L([(b2[0], 'xb', 76, WHITE)], 850, x=46),
        L([(b2[1], 'rg', 64, WHITE), (b2[2], 'xb', 64, RED)], 916, x=46)]),
    dict(t0=15.75, t1=21.62, typ=0.75, glow=GREEN, lines=[
        L([(b3[0], 'xb', 76, WHITE)], 830, x=46),
        L([(b3[1], 'rg', 62, WHITE)], 893, x=46),
        L([(b3[2], 'xb', 62, WHITE)], 953, x=46)]),
    dict(t0=22.0, t1=26.05, typ=0.9, glow=(10, 60, 30), fade_out=0.35, lines=[
        L([(b4[0], 'xb', 64, WHITE)], 262),
        L([(b4[1], 'xb', 64, WHITE)], 320),
        L([(b4[2], 'sb', 26, WHITE), (b4[3], 'xb', 54, CYAN)], 374)]),
    dict(t0=32.0, t1=36.2, typ=0.6, glow=GREEN, fade_out=0.25, lines=[
        L([(b5[0], 'sb', 50, WHITE)], 176),
        L([(b5[1], 'sb', 50, WHITE)], 232)]),
    dict(t0=37.0, t1=41.3, typ=0.7, glow=GREEN, lines=[
        L([(b6[0], 'xb', 58, WHITE)], 856),
        L([(b6[1], 'xb', 50, WHITE)], 912)]),
]
LABELS = [
    dict(text=TX['before'], t0=32.0, t1=36.2, cx=168, cy=432),
    dict(text=TX['after'], t0=32.5, t1=36.2, cx=549, cy=432),
]
PLUS = [
    dict(text='PLUS', f='mb', s=58, col=CYAN, y=732, right=True, t0=41.50),
    dict(text=TX['frakt'], f='mb', s=58, col=YEL, y=794, t0=41.62),
    dict(text=TX['dager'], f='mb', s=76, col=YEL, y=876, t0=41.85),
    dict(text=TX['gar'], f='mbo', s=31, col=WHITE, y=943, t0=42.0),
]
PLUS_END = 46.3
BOX1, BOX2 = TX['box1'], TX['box2']
END_T0 = 46.45

# captions for the voice (0-6.4 s): (text, start, end, y)
CAPS = []


def fit_line(line):
    """scale runs so the line fits maxw"""
    w = sum(font(k, s).getlength(t) for t, k, s, c in line['runs'])
    sc = min(1.0, line['maxw'] / w) if w else 1
    runs = [(t, k, max(10, int(s * sc)), c) for t, k, s, c in line['runs']]
    return runs, sum(font(k, s).getlength(t) for t, k, s, c in runs)


def render_block(b, nchars):
    """RGBA layer with the first nchars characters of the block (reading order)."""
    txt = Image.new('L', (W, H), 0)
    col = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dt, dc = ImageDraw.Draw(txt), ImageDraw.Draw(col)
    left = nchars
    for line in b['lines']:
        runs, lw = fit_line(line)
        x = line['x'] if line['x'] is not None else (W - lw) / 2
        for t, k, s, c in runs:
            f = font(k, s)
            show = t[:max(0, left)]
            left -= len(t)
            if show:
                y = line['y'] - (f.getbbox('ÅHg')[1] + f.getbbox('ÅHg')[3]) / 2
                dt.text((x, y), show, font=f, fill=255)
                dc.text((x, y), show, font=f, fill=c + (255,))
            x += f.getlength(t)
    a = np.asarray(txt).astype(np.float32) / 255
    g = cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5), np.uint8)), (0, 0), 9)
    g2 = cv2.GaussianBlur(a, (0, 0), 3)
    glow = np.clip(g * 1.6 + g2 * 0.8, 0, 1) * 0.95
    out = np.zeros((H, W, 4), np.float32)
    gc = np.array(b['glow'], np.float32) / 255
    out[..., :3] = gc
    out[..., 3] = glow
    ct = np.asarray(col).astype(np.float32) / 255
    al = ct[..., 3:4]
    rgb = ct[..., :3] * al + out[..., :3] * out[..., 3:4] * (1 - al)
    alpha = al + out[..., 3:4] * (1 - al)
    rgb = np.where(alpha > 1e-4, rgb / np.maximum(alpha, 1e-4), 0)
    return np.concatenate([rgb, alpha], axis=2)


_bc = {}
def block_layer(bi, n):
    if (bi, n) not in _bc:
        _bc[(bi, n)] = render_block(BLOCKS[bi], n)
    return _bc[(bi, n)]


def total_chars(b):
    return sum(len(t) for line in b['lines'] for t, *_ in line['runs'])


def over(img, layer, alpha=1.0):
    a = layer[..., 3:4] * alpha
    return img * (1 - a) + layer[..., :3] * a


def text_layer(draw_fn):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im), im)
    return np.asarray(im).astype(np.float32) / 255


# static layers
def _labels(d, im):
    f = font('xb', 58)
    for lb in LABELS:
        pass
LABEL_L = {}
for lb in LABELS:
    def fn(d, im, lb=lb):
        f = font('xb', 58)
        w = f.getlength(lb['text'])
        bb = f.getbbox(lb['text'])
        y = lb['cy'] - (bb[1] + bb[3]) / 2
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((lb['cx'] - w / 2 + 2, y + 3), lb['text'], font=f, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
        d.text((lb['cx'] - w / 2, y), lb['text'], font=f, fill=(255, 255, 255, 255))
    LABEL_L[lb['text']] = text_layer(fn)

PLUS_L = []
right_edge = 24 + font('mb', 58).getlength(TX['frakt'])
for p in PLUS:
    def fn(d, im, p=p):
        f = font(p['f'], p['s'])
        w = f.getlength(p['text'])
        bb = f.getbbox(p['text'])
        x = right_edge - w if p.get('right') else 24
        y = p['y'] - (bb[1] + bb[3]) / 2
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x + 2, y + 3), p['text'], font=f, fill=(0, 0, 0, 120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
        d.text((x, y), p['text'], font=f, fill=p['col'] + (255,))
    PLUS_L.append(text_layer(fn))

CAP_L = {}
def cap_layer(text, y):
    if (text, y) not in CAP_L:
        def fn(d, im):
            f = font('mx', 58)
            if f.getlength(text) > 660:
                f = font('mx', int(58 * 660 / f.getlength(text)))
            w = f.getlength(text)
            bb = f.getbbox(text)
            d.text(((W - w) / 2, y - (bb[1] + bb[3]) / 2), text, font=f, fill=(255, 255, 255, 255),
                   stroke_width=5, stroke_fill=(0, 0, 0, 255))
        CAP_L[(text, y)] = text_layer(fn)
    return CAP_L[(text, y)]

END = np.asarray(Image.open(S0 + f'nodk6/ec/out/v61_{LANG}.png').convert('RGB')).astype(np.float32) / 255


def offer_boxes(img_u8, t):
    """The base here is the Swedish frame: find its white offer bars (wide white components), clear their text and
    write the new text (upper bar BOX1, lower bar BOX2)."""
    reg = img_u8[40:560]
    white = reg.min(axis=2) > 232
    rowf = white.mean(axis=1)
    bands, y = [], 0
    while y < len(rowf):
        if rowf[y] > 0.5:
            y0 = y
            while y < len(rowf) and rowf[y] > 0.3:
                y += 1
            if 14 <= y - y0 <= 230:
                cols = np.where(white[y0:y].mean(axis=0) > 0.5)[0]
                if len(cols) > 300:
                    bands.append([int(cols.min()), y0 + 40, int(cols.max()), y + 40])
        y += 1
    bands.sort(key=lambda b: b[1])
    if len(bands) >= 2:
        mg = [bands[0]]
        for bb in bands[1:]:
            if bb[1] - mg[-1][3] < 3: mg[-1] = [min(mg[-1][0], bb[0]), mg[-1][1], max(mg[-1][2], bb[2]), bb[3]]
            else: mg.append(bb)
        bands = sorted(sorted(mg, key=lambda b: -(b[3] - b[1]))[:2], key=lambda b: b[1]) if len(mg) > 2 else mg
    if len(bands) == 1 and bands[0][3] - bands[0][1] > 75:
        x0, y0, x1, y1 = bands[0]
        dk = (img_u8[y0:y1, x0:x1].max(axis=2) < 90).mean(axis=1) < 0.002
        runs, cur = [], None
        for i, v in enumerate(dk):
            if v and cur is None: cur = i
            if (not v or i == len(dk) - 1) and cur is not None: runs.append((cur, i)); cur = None
        inner = [r for r in runs if r[0] > 3 and r[1] < len(dk) - 3]
        if inner:
            r = max(inner, key=lambda r: r[1] - r[0]); mid = y0 + (r[0] + r[1]) // 2
            bands = [[x0, y0, x1, mid], [x0, mid, x1, y1]]
    bands.sort(key=lambda b: b[1])
    if not bands:
        return img_u8, []
    im = Image.fromarray(img_u8)
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in bands:
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=(255, 255, 255))
    if len(bands) != 2:
        return np.asarray(im), bands
    texts = [BOX1, BOX2]
    h1 = bands[0][3] - bands[0][1]
    for (x0, y0, x1, y1), txt, frac in zip(bands, texts, (0.66, 0.56)):
        hgt = min(y1 - y0, h1)
        s_ = int(hgt * frac)
        f = font('xb', max(10, s_))
        while f.getlength(txt) > (x1 - x0) - 28 and s_ > 10:
            s_ -= 1
            f = font('xb', s_)
        bb = f.getbbox(txt)
        d.text((x0 + 14, (y0 + y1) / 2 - (bb[1] + bb[3]) / 2), txt, font=f, fill=(12, 12, 12))
    return np.asarray(im), bands


def main():
    def rd(p):
        g = imageio_ffmpeg.read_frames(p, pix_fmt='rgb24'); next(g)
        return [np.frombuffer(f, np.uint8).reshape(H, W, 3) for f in g]
    tf = rd(S0 + 'nodk6/tf/v61.mp4'); part = rd(S0 + 'nodk6/clean/parts/v61plus.mp4')
    clean = tf[:992] + part
    N = int(round(DUR * FPS))
    wr = imageio_ffmpeg.write_frames(S0 + f'nodk6/clean/v61_{LANG}.mp4', (W, H), fps=FPS, codec='libx264', pix_fmt_in='rgb24',
                                     macro_block_size=1, output_params=['-crf', '17', '-preset', 'medium'])
    wr.send(None)
    log = {}
    for i in range(N):
        t = i / FPS
        base = clean[min(i, len(clean) - 1)]
        if False:
            reg = base[820:980, 0:460].astype(int)
            ym = ((reg[..., 0] > 165) & (reg[..., 1] > 150) & (reg[..., 2] < 120)).astype(np.uint8) * 255
            if ym.sum() > 255 * 30:
                ym = cv2.dilate(ym, np.ones((11, 11), np.uint8))
                b2 = base.copy()
                b2[820:980, 0:460] = cv2.inpaint(np.ascontiguousarray(base[820:980, 0:460]), ym, 7, cv2.INPAINT_TELEA)
                base = b2
        if 41.7 <= t <= 46.0:
            base, bands = offer_boxes(base.copy(), t)
            log[round(t, 2)] = len(bands)
        img = base.astype(np.float32) / 255
        for bi, b in enumerate(BLOCKS):
            if b['t0'] <= t < b['t1']:
                n = total_chars(b)
                k = min(n, int(math.ceil(n * (t - b['t0']) / b['typ'])))
                a = 1.0
                fo = b.get('fade_out')
                if fo and t > b['t1'] - fo:
                    a = max(0.0, (b['t1'] - t) / fo)
                if k > 0:
                    img = over(img, block_layer(bi, k), a)
        for lb in LABELS:
            if lb['t0'] <= t < lb['t1']:
                a = min(1.0, (t - lb['t0']) / 0.12) * (min(1.0, (lb['t1'] - t) / 0.2))
                img = over(img, LABEL_L[lb['text']], a)
        for p, lay in zip(PLUS, PLUS_L):
            if p['t0'] <= t < PLUS_END:
                prog = min(1.0, (t - p['t0']) / 0.25)
                dx = int((1 - (1 - (1 - prog) ** 3)) * -420)
                lay2 = np.roll(lay, dx, axis=1) if dx else lay
                if dx:
                    lay2[:, W + dx:] = 0
                img = over(img, lay2, min(1.0, prog * 2))
        for txt, s, e, y in CAPS:
            if s <= t < e:
                img = over(img, cap_layer(txt, y), min(1.0, (t - s) / 0.04))
        if t >= END_T0:
            a = min(1.0, (t - END_T0) / 0.3)
            img = img * (1 - a) + END * a
        wr.send(np.ascontiguousarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))
    wr.close()
    json.dump(log, open(S0 + f'nodk6/status/v61_bands_{LANG}.json', 'w'))
    print('frames', N)


if __name__ == '__main__':
    main()
