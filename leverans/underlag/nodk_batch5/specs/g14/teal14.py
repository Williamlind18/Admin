"""NO/DA versions of video54's cyan offer lines (cyan fill, thick black outline, soft shadow), with the Swedish pop-in.
usage: teal14.py LANG   -> ovl/LANG/ov/14_b8c4/t#/%04d.png + spec items"""
import json, os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
L = sys.argv[1]; FONT = '/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf'; W, H, fps = 720, 1280, 30
rec = {f: b for f, b in json.load(open('g14/teal.json'))}
SP = [  # frames a..b, static frame, texts
    (1749, 1830, 1800, dict(no=['KJØP 2 FÅ 2 +'], da=['KØB 2 FÅ 2 +'])),
    (1830, 1860, 1850, dict(no=['FRI FRAKT!'], da=['FRI FRAGT!'])),
    (1860, 1914, 1900, dict(no=['FIRE PAKKER TIL', 'PRISEN AV TO.'], da=['FIRE PAKKER TIL', 'PRISEN AF TO.'])),
    (1914, 1984, 1950, dict(no=['CA. 250 KR/PAKKE'], da=['CA. 250 KR/PAKKE'])),
    (2130, 2184, 2160, dict(no=['30 DAGERS PENGENE-', 'TILBAKE-GARANTI'], da=['30 DAGES PENGENE-', 'TILBAGE-GARANTI'])),
    (2391, 2434, 2420, dict(no=['KLIKK NEDENFOR', 'OG BESTILL NÅ.'], da=['KLIK NEDENFOR', 'OG BESTIL NU.']))]
def boxes(f): return [b for b in rec.get(f, []) if not (620 <= b[1] <= 650 and b[3] < 14)]
od = f'ovl/{L}/ov/14_b8c4'; os.makedirs(od, exist_ok=True)
sp = f'{od}/spec.json'; so = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
for n, (a, b, sf, T) in enumerate(SP):
    sb = boxes(sf); lines = T[L]
    hs = 42 if n == 0 else min(h for x, y, w, h in sb)   # a line without accents (the first one has Ö)
    size = hs / 0.92; K = 2
    f = ImageFont.truetype(FONT, int(round(size * K))); st = max(2, int(round(0.11 * size * K)))
    lay = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (x, y, w, h), t in zip(sb, lines):
        cx, cy = (x + w / 2) * K, (y + h - hs / 2) * K
        l, tt, r, bt = f.getbbox(t, stroke_width=st); lh, th_, _, bh = f.getbbox('H')
        while r - l > 0.96 * W * K:
            f = ImageFont.truetype(FONT, int(f.size * 0.97)); st = max(2, int(round(0.11 * f.size))); l, tt, r, bt = f.getbbox(t, stroke_width=st); lh, th_, _, bh = f.getbbox('H')
        d.text((cx - (l + r) / 2, cy - (th_ + bh) / 2), t, font=f, fill=(24, 226, 214, 255), stroke_width=st, stroke_fill=(10, 10, 10, 255))
    a_ = np.asarray(lay)[:, :, 3]
    sh = Image.fromarray(np.dstack([np.zeros_like(a_)] * 3 + [(a_ * 0.55).astype(np.uint8)])).filter(ImageFilter.GaussianBlur(5 * K))
    full = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); full.alpha_composite(sh, (0, 3 * K)); full.alpha_composite(lay)
    full = np.asarray(full.resize((W, H), Image.LANCZOS))
    ys, xs = np.where(full[:, :, 3] > 0); gcx, gcy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    sw = sum(w for x, y, w, h in sb)
    dd = f'{od}/t{n}'; os.makedirs(dd, exist_ok=True)
    for i, fr in enumerate(range(a, b)):
        bx = boxes(fr); s = min(1.0, sum(w for x, y, w, h in bx) / sw) if bx and len(bx) == len(sb) else 1.0
        if s > 0.97 or i > 8: img = full
        else:
            M = np.float32([[s, 0, gcx * (1 - s)], [0, s, gcy * (1 - s)]])
            img = cv2.warpAffine(full, M, (W, H), flags=cv2.INTER_LINEAR)
        cv2.imwrite(f'{dd}/{i:04d}.png', cv2.cvtColor(img, cv2.COLOR_RGBA2BGRA))
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sp))))
    pat = os.path.relpath(os.path.abspath(dd) + '/%04d.png', root)
    so['items'] = [x for x in so['items'] if x['pattern'] != pat]
    so['items'].append(dict(kind='seq', pattern=pat, n=b - a, t0=round(a / fps, 4), t1=round(b / fps, 4)))
    print(L, n, lines, 'size', round(size, 1))
json.dump(so, open(sp, 'w'), indent=1)
