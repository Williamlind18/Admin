"""NO/DA version of video65_render.py (Cooper, b9.1 C5): same detection and animation, Norwegian or Danish texts.
video65 base picture: the LaMa-cleaned footage with the original's on-screen graphics redone in Swedish, plus our
closing still. Captions and audio are added afterwards by render_ov.py.

Per frame (detected on the original src.mp4, drawn on the cleaned base):
  7825-7900  chat bubbles: the text inside the blue bubbles is retyped in Swedish at the original's typing pace
             ("Han ska ingenstans." / "Tack, morfar"), the "Emily // 12:30" labels become "Emma // 12:30".
  8433-8498  teal offer pills (open/close animation kept): "KÖP 2 FÅ 2 GRATIS" / "+ FRI FRAKT".
  8500-8550  "$9.99" -> LaMa-inpainted, "250 KR" in the same cyan/white style and scale animation.
  8552-8615  60-day badge -> LaMa-inpainted, our 30-day badge with the same scale animation.
  8642-end   fade to our closing still (the original fades to its white end card over the same frames).

Usage: render65.py BASE.mp4 OUT.mp4 [--start F --end F] [--png F,F,...]
"""
import argparse, math, subprocess, sys, time
import cv2, numpy as np, torch
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("out")
ap.add_argument("--src", default="src.mp4")
ap.add_argument("--start", type=int, default=0); ap.add_argument("--end", type=int, default=8718)
ap.add_argument("--png", default="")
ap.add_argument("--crf", default="14")
ap.add_argument("--endcard", required=True)
ap.add_argument("--lang", required=True, choices=["no", "da"])
ap.add_argument("--mix"); ap.add_argument("--ass")   # final render: captions + mix in the same pass
a = ap.parse_args()
W, H, FPS = 720, 1280, "2997/125"
NF = 8718
LAST_BASE = 8642          # last frame the LaMa output has
PNG = {int(x) for x in a.png.split(",") if x}

torch.set_num_threads(2)
LAMA = torch.jit.load("/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt", map_location="cpu").eval()
TX = {"no": dict(chat=["Han skal ingen steder.", "Takk, morfar"], top="KJØP 2 FÅ 2 GRATIS", bot="+ GRATIS FRAKT", money="PENGENE TILBAKE",
                 days="DAGERS", oxy=["OKSYGENBASERT", "BLEKEMIDDEL"]),
      "da": dict(chat=["Han skal ingen steder.", "Tak, morfar"], top="KØB 2 FÅ 2 GRATIS", bot="+ FRI FRAGT", money="PENGENE TILBAGE",
                 days="DAGES", oxy=["ILTBASERET", "BLEGEMIDDEL"])}[a.lang]


def lama(img, mask):
    """Inpaint mask (bool HxW) in img (RGB uint8) with LaMa on a crop around it."""
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return img
    c0 = max(0, (ys.min() - 64) // 8 * 8); c1 = min(H, ((ys.max() + 64 + 7) // 8) * 8)
    d0 = max(0, (xs.min() - 96) // 8 * 8); d1 = min(W, ((xs.max() + 96 + 7) // 8) * 8)
    crop = img[c0:c1, d0:d1]
    m = mask[c0:c1, d0:d1].astype(np.float32)
    with torch.no_grad():
        out = LAMA(torch.from_numpy(crop).permute(2, 0, 1)[None].float() / 255, torch.from_numpy(m)[None, None])
    out = out[0].permute(1, 2, 0).clamp(0, 1).numpy()[: crop.shape[0], : crop.shape[1]] * 255
    res = img.copy()
    res[c0:c1, d0:d1] = (out * m[..., None] + crop * (1 - m[..., None])).astype(np.uint8)
    return res


FD = "/tmp/claude-0/s/088234394265/scratchpad"
FONTS = {"Roboto-Regular": (f"{FD}/fonts_dl/Roboto-var.ttf", [400, 100]), "Roboto-Bold": (f"{FD}/fonts_dl/Roboto-var.ttf", [700, 100]),
         "Montserrat-Black": (f"{FD}/fonts2/Montserrat-Black.ttf", None), "Montserrat-ExtraBold": (f"{FD}/fonts/Montserrat-ExtraBold.ttf", None),
         "Montserrat-BlackItalic": (f"{FD}/fonts_dl/Montserrat-Italic[wght].ttf", [900])}


def font(name, size):
    path, ax = FONTS[name]
    f = ImageFont.truetype(path, max(4, int(round(size))))
    if ax:
        f.set_variation_by_axes(ax)
    return f


def paste_rgba(img, layer, x, y):
    """Alpha-composite an RGBA PIL image onto the RGB numpy frame at (x, y) (top-left, may be off-frame)."""
    lw, lh = layer.size
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + lw), min(H, y + lh)
    if x1 <= x0 or y1 <= y0:
        return img
    arr = np.asarray(layer).astype(np.float32)[y0 - y:y1 - y, x0 - x:x1 - x]
    al = arr[..., 3:4] / 255
    img[y0:y1, x0:x1] = (arr[..., :3] * al + img[y0:y1, x0:x1] * (1 - al)).astype(np.uint8)
    return img


# ---------------------------------------------------------------- chat bubbles
BLUE = np.array([38, 163, 248], np.uint8)
ORIG = ["He's not going anywhere.", "Thank you, grandpa"]
SV = TX["chat"]
FT33 = font("Roboto-Regular", 33)
OW = [[0] + [FT33.getbbox(s[:k])[2] for k in range(1, len(s) + 1)] for s in ORIG]   # ink right edge of each prefix


def bubbles(s):
    r, g, b = [s[..., k].astype(int) for k in range(3)]
    blue = ((b > 200) & (r < 90) & (g > 120) & (g < 200)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(blue, 8)
    comps = [tuple(int(v) for v in st[k][:4]) for k in range(1, n) if st[k][4] > 800]
    return sorted(comps, key=lambda c: c[1])


def chat(img, s, f):
    comps = bubbles(s)
    blur = {7899: 4, 7900: 24}.get(f, 0)
    for i, (bx, by, bw, bh) in enumerate(comps):
        idx = i if len(comps) == 2 else 0
        sx, sy = bw / 632, bh / 170
        # 1) how far the original has typed
        tx0, tx1 = int(bx + 40 * sx), int(bx + bw - 40 * sx)
        ty0, ty1 = int(by + 28 * sy), int(by + 112 * sy)
        reg = s[max(0, ty0):ty1, max(0, tx0):tx1]
        cols = np.nonzero((reg.min(2) > 170).sum(0) > 0)[0]
        if len(cols):
            wtxt = (tx0 + cols.max() - (bx + 67 * sx)) / max(sx, 1e-3)
            k = max(j for j, w in enumerate(OW[idx]) if w <= wtxt + 8)
        else:
            k = 0
        n = len(SV[idx]) if k >= len(ORIG[idx]) else round(k / len(ORIG[idx]) * len(SV[idx]))
        # 2) wipe the original text, draw the Swedish text
        img[max(0, ty0):ty1, max(0, tx0):tx1] = BLUE
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if n:
            ft = font("Roboto-Regular", 33 * sx)
            d.text((bx + 67 * sx, by + 61 * sy - ft.getbbox("H")[1]), SV[idx][:n], font=ft, fill=(255, 255, 255, 255))
        # 3) the label above the bubble
        lx0, lx1 = int(bx + 55 * sx), int(bx + 300 * sx)
        ly0, ly1 = int(by - 54 * sy), int(by - 4 * sy)
        lab = None
        if ly1 > 0 and lx1 > lx0:
            L = s[max(0, ly0):ly1, max(0, lx0):lx1]
            lm = (L.min(2) > 150).astype(np.uint8)
            if lm.sum() > 30:
                strength = min(1.0, lm.sum() / 400)
                lm = cv2.dilate(lm, np.ones((5, 5), np.uint8))
                full = np.zeros((H, W), np.uint8)
                full[max(0, ly0):ly1, max(0, lx0):lx1] = lm
                img[:] = cv2.inpaint(img, full, 5, cv2.INPAINT_TELEA)
                fl = font("Roboto-Regular", 31 * sx)
                d.text((bx + 67 * sx, by - 42 * sy - fl.getbbox("E")[1]), "Emma // 12:30", font=fl,
                       fill=(255, 255, 255, int(255 * strength)))
                lab = (max(0, ly0), ly1, max(0, lx0), lx1)
        if blur:
            k = np.ones((1, blur), np.float32) / blur
            arr = np.asarray(lay).astype(np.float32)
            arr = cv2.filter2D(arr, -1, k)
            lay = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        img = paste_rgba(img, lay, 0, 0)
        if blur and lab:
            y0, y1, x0, x1 = lab
            img[y0:y1, x0:x1] = cv2.blur(img[y0:y1, x0:x1], (blur, 1))
    return img


# ---------------------------------------------------------------- offer pills
TEAL = (21, 226, 214)


def make_pill(w, h, text, size):
    p = Image.new("RGBA", (w, h), TEAL + (255,))
    d = ImageDraw.Draw(p)
    while font("Roboto-Bold", size).getlength(text) > w - 34:
        size -= 1
    ft = font("Roboto-Bold", size)
    bb = ft.getbbox(text)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=ft, fill="white")
    return p


PILL_TOP = make_pill(564 - 155 + 1, 300 - 238 + 1, TX["top"], 40)
PILL_BOT = make_pill(555 - 162 + 1, 881 - 818 + 1, TX["bot"], 40)


def teal_box(s, y0, y1):
    r, g, b = [s[y0:y1, :, k].astype(int) for k in range(3)]
    m = (g > 170) & (b > 170) & (r < 120) & (np.abs(g - b) < 45)
    rows = np.nonzero(m.sum(1) > 40)[0]
    cols = np.nonzero(m.sum(0) > 3)[0]
    if not len(rows) or not len(cols):
        return None
    return cols.min(), cols.max(), y0 + rows.min(), y0 + rows.max()


def pills(img, s):
    for (y0, y1, pill, X0, Y0) in ((150, 400, PILL_TOP, 155, 238), (700, 1000, PILL_BOT, 162, 818)):
        bx = teal_box(s, y0, y1)
        if bx is None:
            continue
        x0, x1, t0, t1 = bx
        hh = min(pill.size[1], t1 - Y0 + 1)
        if hh < 4:
            continue
        # cover the original's teal (and its anti-aliased edge) with our pill, clipped like the reveal
        img[t0:t1 + 1, max(0, x0):x1 + 1] = TEAL
        img = paste_rgba(img, pill.crop((0, 0, pill.size[0], hh)), X0, Y0)
    return img


# ---------------------------------------------------------------- price
PRICE_W = 498


def make_price():
    ft = font("Montserrat-Black", 150)
    text = "250 KR"
    bb = ft.getbbox(text, stroke_width=11)
    lay = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((10 - bb[0] + 3, 10 - bb[1] + 7), text, font=ft, fill=(0, 40, 60, 90), stroke_width=11, stroke_fill=(0, 40, 60, 90))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(lay)
    d.text((10 - bb[0], 10 - bb[1]), text, font=ft, fill=(71, 216, 229, 255), stroke_width=11, stroke_fill=(255, 255, 255, 255))
    return lay


PRICE = make_price()


def sat_mask(s):
    r, g, b = [s[..., k].astype(int) for k in range(3)]
    return (g - r > 70) & (b - r > 50) & (g > 110)


def big_box(m, x0, x1, y0, y1, minpx=150):
    mm = m[y0:y1, x0:x1].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(mm, 8)
    keep = np.zeros_like(mm)
    for k in range(1, n):
        if st[k][4] > minpx:
            keep[lab == k] = 1
    if not keep.any():
        return None, None
    full = np.zeros((H, W), np.uint8)
    full[y0:y1, x0:x1] = keep
    ys, xs = np.nonzero(full)
    return full, (xs.min(), xs.max(), ys.min(), ys.max())


def price(img, s):
    m, bx = big_box(sat_mask(s), 0, W, 450, 800)
    if m is None:
        return img
    mask = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0
    img = lama(img, mask)
    x0, x1, y0, y1 = bx
    sc = (x1 - x0 + 1) / PRICE_W
    lay = PRICE.resize((max(1, int(PRICE.size[0] * sc * PRICE_W / (PRICE.size[0] - 20))), max(1, int(PRICE.size[1] * sc * PRICE_W / (PRICE.size[0] - 20)))), Image.LANCZOS)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return paste_rgba(img, lay, int(cx - lay.size[0] / 2), int(cy - lay.size[1] / 2 + 4 * sc))


# ---------------------------------------------------------------- 30-day badge
BW, BH = 274, 244          # settled size of the original badge (incl. ribbon)
DARK = (17, 112, 104)
MID = (34, 170, 152)
LIGHT = (92, 214, 192)


def arc_text(base, text, ft, cx, cy, radius, start_deg, end_deg, fill, top=True):
    """Draw text along a circle arc (top arc reads left->right clockwise; bottom arc counter-clockwise)."""
    d = ImageDraw.Draw(base)
    widths = [ft.getlength(ch) for ch in text]
    total = sum(widths)
    span = math.radians(end_deg - start_deg)
    track = (span * radius - total) / max(1, len(text) - 1)
    ang = math.radians(start_deg)
    for ch, w in zip(text, widths):
        a_mid = ang + (w / 2) / radius * (1 if top else 1)
        size = int(ft.size * 1.6)
        g = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((size - w / 2, size - ft.size * 0.62), ch, font=ft, fill=fill)
        if top:
            px, py = cx + radius * math.sin(a_mid), cy - radius * math.cos(a_mid)
            g = g.rotate(-math.degrees(a_mid), resample=Image.BICUBIC)
        else:
            px, py = cx + radius * math.sin(a_mid), cy + radius * math.cos(a_mid)
            g = g.rotate(math.degrees(a_mid), resample=Image.BICUBIC)
        base.alpha_composite(g, (int(px - size), int(py - size)))
        ang += (w + track) / radius


def star4(d, cx, cy, r, fill):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.32
        a = k * math.pi / 4
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    d.polygon(pts, fill=fill)


def make_badge():
    S = 4                                  # supersampling
    w, h = BW * S, BH * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, R = 146 * S, 112 * S, 112 * S  # circle centre/radius (settled coords inside the 274x244 box)
    d.ellipse((cx - R - 2 * S, cy - R - 2 * S, cx + R + 2 * S, cy + R + 2 * S), fill=(255, 255, 255, 255))
    d.ellipse((cx - R + 3 * S, cy - R + 3 * S, cx + R - 3 * S, cy + R - 3 * S), fill=DARK + (255,))
    ri = 72 * S
    d.ellipse((cx - ri - 4 * S, cy - ri - 4 * S, cx + ri + 4 * S, cy + ri + 4 * S), fill=(255, 255, 255, 255))
    d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=(250, 253, 252, 255))
    arc_text(im, TX["money"], font("Montserrat-ExtraBold", 17 * S), cx, cy, 92 * S, -78, 78, (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for ang in (-100, 100):
        a = math.radians(ang)
        star4(d, cx + 92 * S * math.sin(a), cy - 92 * S * math.cos(a), 7 * S, (255, 255, 255, 255))
    f30 = font("Montserrat-Black", 74 * S)
    bb = f30.getbbox("30")
    d.text((cx - (bb[2] + bb[0]) / 2, cy - 58 * S - bb[1]), "30", font=f30, fill=DARK + (255,))
    fd = font("Montserrat-ExtraBold", 19 * S)
    bb = fd.getbbox(TX["days"])
    d.text((cx - (bb[2] + bb[0]) / 2, cy + 8 * S - bb[1]), TX["days"], font=fd, fill=DARK + (255,))
    # ribbon: a slightly tilted band with folded ends
    rib = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    y0, y1 = cy + 34 * S, cy + 76 * S
    rd.polygon([(4 * S, y0 + 10 * S), (34 * S, y0 + 4 * S), (34 * S, y1 + 4 * S), (4 * S, y1 + 10 * S), (18 * S, (y0 + y1) / 2 + 7 * S)], fill=MID + (255,))
    rd.polygon([(w - 4 * S, y0 + 10 * S), (w - 34 * S, y0 + 4 * S), (w - 34 * S, y1 + 4 * S), (w - 4 * S, y1 + 10 * S), (w - 18 * S, (y0 + y1) / 2 + 7 * S)], fill=MID + (255,))
    rd.rounded_rectangle((28 * S, y0, w - 28 * S, y1), 4 * S, fill=LIGHT + (255,), outline=(255, 255, 255, 255), width=2 * S)
    fg = font("Montserrat-ExtraBold", 24 * S)
    bb = fg.getbbox("GARANTI")
    rd.text((cx - (bb[2] + bb[0]) / 2, (y0 + y1) / 2 - (bb[3] + bb[1]) / 2), "GARANTI", font=fg, fill=(255, 255, 255, 255))
    rib = rib.rotate(-9, resample=Image.BICUBIC, center=(cx, (y0 + y1) / 2))
    im.alpha_composite(rib)
    return im.resize((BW, BH), Image.LANCZOS)


BADGE = make_badge()


def badge(img, s, f):
    m, bx = big_box(sat_mask(s), 330, W, 230, 700)
    if m is None:
        return img
    pts = cv2.findNonZero(m)
    hull = cv2.convexHull(pts)
    hm = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(hm, hull, 1)
    moving = f <= 8557 or f >= 8606            # pop-in / pulse-out frames carry a white glow around the badge
    k = 61 if moving else 25
    mask = cv2.dilate(hm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    x0, x1, y0, y1 = bx
    if moving:   # the zoom animation leaves a faint, larger ghost copy: clear a wider disc
        cv2.circle(mask, (int((x0 + x1) / 2), int((y0 + y1) / 2)), int(0.5 * max(x1 - x0, y1 - y0) * 1.45), 1, -1)
    img = lama(img, mask > 0)
    sc = (x1 - x0 + 1) / BW
    lay = BADGE.resize((max(1, int(BW * sc)), max(1, int(BH * sc))), Image.LANCZOS)
    bl = {8552: 3, 8553: 2, 8554: 1, 8613: 1, 8614: 2, 8615: 3}.get(f, 0)
    if bl:
        lay = lay.filter(ImageFilter.GaussianBlur(bl))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return paste_rgba(img, lay, int(cx - lay.size[0] / 2), int(cy - lay.size[1] / 2))



# ---------------------------------------------------------------- "OXYGEN BLEACH" -> "SYREBASERAT / BLEKMEDEL"
# 4673 is the empty dark background; 4674-4699 the two glowing italic lines slide in from the left (motion blur),
# then hold. We rebuild those frames from the empty plate plus our lines, following each original line's position.
OXY = {"plate": None}
OXY_LINES = [(TX["oxy"][0], (540, 642), 598), (TX["oxy"][1], (642, 745), 680)]   # text, rows of the original line, centre y
OXY_SZ = 76
while max(font("Montserrat-BlackItalic", OXY_SZ).getlength(t) for t, _, _ in OXY_LINES) > 640:
    OXY_SZ -= 1
OXY_FT = font("Montserrat-BlackItalic", OXY_SZ)


OXY_P = {  # per-frame reveal progress of each line (the original flips each line in over ~3 frames, line 2 one frame later)
    TX["oxy"][0]: {4674: 0.35, 4675: 0.7, 4676: 0.92},
    TX["oxy"][1]: {4675: 0.3, 4676: 0.6, 4677: 0.85},
}


def oxy_line_layer(text, cy, p):
    """Line mask at reveal progress p (0..1): squeezed horizontally, shifted left, motion-blurred, faded."""
    bb = OXY_FT.getbbox(text)
    tw, th = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    t = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(t).text((4 - bb[0], 4 - bb[1]), text, font=OXY_FT, fill=255)
    if p < 1:
        t = t.resize((max(4, int(tw * (0.55 + 0.45 * p))), th), Image.LANCZOS)
    lay = Image.new("L", (W, H), 0)
    x = int(360 - t.size[0] / 2 - (1 - p) * 260)
    lay.paste(t, (x, int(cy - th / 2)))
    arr = np.asarray(lay, np.float32) * min(1.0, 0.25 + p)
    blur = int((1 - p) * 140)
    if blur > 1:
        arr = cv2.filter2D(arr, -1, np.ones((1, blur), np.float32) / blur)
    return arr / 255


def oxy(img, s, f):
    if f == 4673:
        OXY["plate"] = s.astype(np.float32)
        return img
    out = OXY["plate"].copy()
    core = np.zeros((H, W), np.float32)
    for text, _, cy in OXY_LINES:
        p = OXY_P[text].get(f, 1.0 if f > max(OXY_P[text]) else 0.0)
        if p > 0:
            core = np.maximum(core, oxy_line_layer(text, cy, p))
    g1 = cv2.GaussianBlur(core, (0, 0), 9)
    g2 = cv2.GaussianBlur(core, (0, 0), 34)
    for m, col, k in ((g2, (110, 150, 230), 0.55), (g1, (150, 190, 255), 0.8), (core, (202, 228, 255), 1.0)):
        a = np.clip(m * k, 0, 1)[..., None]
        out = out * (1 - a) + np.array(col, np.float32) * a
    return out.clip(0, 255).astype(np.uint8)


# ---------------------------------------------------------------- main loop
END = np.asarray(Image.open(a.endcard).convert("RGB"))


def reader(path, start):
    t = (max(0, start - 3) + 0.25) / (2997 / 125)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t:.5f}", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    for _ in range(start - max(0, start - 3)):
        p.stdout.read(W * H * 3)
    return p


n = W * H * 3
start, end = a.start, min(a.end, NF)
bp = reader(a.base, min(start, LAST_BASE))
sp = reader(a.src, start)
if a.mix:
    dur = NF * 125 / 2997; vmax = int(93 * 8 * 1024 / dur - 170)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-", "-i", a.mix,
                            "-filter_complex", f"[0:v]ass='{a.ass}':fontsdir='{FD}/fonts'[v]", "-map", "[v]", "-map", "1:a", "-t", f"{dur:.3f}",
                            "-c:v", "libx264", "-crf", "20", "-maxrate", f"{vmax}k", "-bufsize", f"{vmax * 2}k", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
else:
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-",
                            "-c:v", "libx264", "-crf", a.crf, "-preset", "medium", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
t0 = time.time()
last = None
if start > LAST_BASE:
    last = np.frombuffer(bp.stdout.read(n), np.uint8).reshape(H, W, 3)
for f in range(start, end):
    sb = sp.stdout.read(n)
    s = np.frombuffer(sb, np.uint8).reshape(H, W, 3) if len(sb) == n else None
    if f <= LAST_BASE:
        bb = bp.stdout.read(n)
        if len(bb) == n:
            last = np.frombuffer(bb, np.uint8).reshape(H, W, 3)
    img = last.copy()
    if 4673 <= f <= 4699:
        img = oxy(img, s, f)
    elif 7825 <= f <= 7900:
        img = chat(img, s, f)
    elif 8433 <= f <= 8498:
        img = pills(img, s)
    elif 8500 <= f <= 8550:
        img = price(img, s)
    elif 8552 <= f <= 8615:
        img = badge(img, s, f)
    if f >= LAST_BASE:
        al = min(1.0, max(0.0, (f - (LAST_BASE - 1)) / 8))
        img = (img * (1 - al) + END * al).astype(np.uint8)
    if f in PNG:
        Image.fromarray(img).save(f"{a.out}.chk_{f}.png")
    enc.stdin.write(np.ascontiguousarray(img).tobytes())
    if f % 500 == 0:
        print(f"frame {f} {time.time() - t0:.0f}s", flush=True)
for p in (bp, sp):
    p.stdout.close(); p.terminate(); p.wait()
enc.stdin.close(); enc.wait()
print("done", start, end, f"{time.time() - t0:.0f}s")
