#!/usr/bin/env python3
"""v62 (C12) NO/DA picture: the Swedish text blocks redrawn in the new language on tf/v62 with the Swedish timing
(per-frame reveal measured from sv vs tf in v62w/lines.json), plus the lid sticker redrawn and tracked.
usage: v62_gfx.py LANG OUT"""
import sys, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
LANG, OUT = sys.argv[1], sys.argv[2]
W, H = 720, 1280; FPS = 24000 / 1001
FX = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
FB = "/tmp/claude-0/s/088234394265/scratchpad/fonts2/Montserrat-Black.ttf"
WH, RD, RD2, TL, GR, YL = (255, 255, 255), (251, 62, 68), (250, 12, 12), (0, 251, 224), (79, 251, 2), (240, 252, 30)
K = (17, 17, 17)
# line: sv segments, NO segments, DA segments; seg = (text, colour, size factor)
LINES = {
 "b1l1": ([("Har du husdjur,", WH, 1)], [("Har du kjæledyr,", WH, 1)], [("Har du kæledyr,", WH, 1)]),
 "b1l2": ([("så här ser ", WH, 1), ("den unkna lukten", RD, 1)], [("slik ser ", WH, 1), ("den innestengte lukten", RD, 1)],
          [("sådan ser ", WH, 1), ("den indelukkede lugt", RD, 1)]),
 "b1l3": ([("faktiskt ut.", WH, 1)], [("faktisk ut.", WH, 1)], [("faktisk ud.", WH, 1)]),
 "b2l1": ([("Den här maskinen", WH, 1)], [("Denne maskinen", WH, 1)], [("Denne maskine", WH, 1)]),
 "b2l2": ([("är bara ", WH, 0.62), ("1 år gammal.", RD2, 1)], [("er bare ", WH, 0.62), ("1 år gammel.", RD2, 1)],
          [("er kun ", WH, 0.62), ("1 år gammel.", RD2, 1)]),
 "b3l1": ([("Kostnad för tekniker", WH, 1)], [("Kostnad for tekniker", WH, 1)], [("Pris for tekniker", WH, 1)]),
 "b3l2": ([("felsökning + service: ", WH, 0.72), ("500–4 500 kr", RD, 1)], [("feilsøking + service: ", WH, 0.72), ("500–4 500 kr", RD, 1)],
          [("fejlfinding + service: ", WH, 0.72), ("500–4.500 kr", RD, 1)]),
 "b4l1": ([("Kostnad för", TL, 1), (" en", WH, 1)], [("Kostnad for", TL, 1), (" én", WH, 1)], [("Pris for", TL, 1), (" én", WH, 1)]),
 "b4l2": ([("Maskinrent-körning:", WH, 1)], [("Maskinren-vask:", WH, 1)], [("Maskinren-vask:", WH, 1)]),
 "b4l3": ([("~20 kr", GR, 1)], [("~20 kr", GR, 1)], [("~20 kr", GR, 1)]),
 "b6l1": ([("30 dagars", YL, 1)], [("30 dagers", YL, 1)], [("30 dages", YL, 1)]),
 "b6l2": ([("pengarna-tillbaka-garanti", WH, 1)], [("pengene-tilbake-garanti", WH, 1)], [("pengene-tilbage-garanti", WH, 1)]),
 "b6l3": ([("Men du märker det", TL, 1)], [("Men du merker det", TL, 1)], [("Men du mærker det", TL, 1)]),
 "b6l4": ([("redan efter första tvätten", YL, 1)], [("allerede etter første vask", YL, 1)], [("allerede efter første vask", YL, 1)]),
 "b7l1": ([("Säg hejdå till", TL, 1)], [("Si farvel til", TL, 1)], [("Sig farvel til", TL, 1)]),
 "b7l2": ([("kläder som luktar unket", YL, 1)], [("klær som lukter innestengt", YL, 1)], [("tøj, der lugter indelukket", YL, 1)]),
 "b7l3": ([("TRYCK NEDAN OCH SÄKRA", K, 1)], [("TRYKK NEDENFOR OG SIKRE", K, 1)], [("TRYK NEDENFOR OG SIKR", K, 1)]),
 "b7l4": ([("ÅRETS BÄSTA ERBJUDANDE.", K, 1)], [("ÅRETS BESTE TILBUD.", K, 1)], [("ÅRETS BEDSTE TILBUD.", K, 1)]),
}
POP = {"b4l1", "b4l2", "b4l3"}; BOX = {"b7l3", "b7l4"}
START = {"b1l2": 130, "b1l3": 138}       # the voice caption pollutes earlier frames
LI = 1 if LANG == "no" else 2
LD = json.load(open("v62w/lines.json"))
STROKE = 2; BOXPAD = 13
def font(sz, f=FX): return ImageFont.truetype(f, max(6, int(round(sz))))
def seg_w(segs, s, stroke):
    return sum(font(s * f).getlength(t) for t, c, f in segs) + 2 * stroke
def line_img(segs, s, box=False):
    """RGBA image of the line at base size s, plus per-character right edges (for the reveal)."""
    stroke = 0 if box else STROKE
    asc = max(font(s * f).getmetrics()[0] for t, c, f in segs); desc = max(font(s * f).getmetrics()[1] for t, c, f in segs)
    w = int(seg_w(segs, s, stroke)) + 4 + (2 * BOXPAD if box else 0); h = asc + desc + 2 * stroke + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 2 + stroke + (BOXPAD if box else 0); edges = []
    for t, c, f in segs:
        fo = font(s * f)
        for ch in t:
            if not box:
                d.text((x, 2 + stroke + asc), ch, font=fo, fill=c + (255,), anchor="ls", stroke_width=stroke, stroke_fill=(20, 20, 20, 235))
            else:
                d.text((x, 2 + asc), ch, font=fo, fill=c + (255,), anchor="ls")
            x += fo.getlength(ch); edges.append(x)
    return im, edges, 2 + stroke + asc
# --- measure the Swedish lines (final ink box) from a frame near the end of each line's life
def rd(p):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
BANDS = {"b1l1": (205, 259), "b1l2": (260, 303), "b1l3": (305, 348), "b2l1": (214, 266), "b2l2": (276, 362), "b3l1": (210, 252),
 "b3l2": (265, 315), "b4l1": (226, 278), "b4l2": (298, 366), "b4l3": (366, 440), "b6l1": (716, 806), "b6l2": (807, 857),
 "b6l3": (876, 922), "b6l4": (934, 978), "b7l1": (215, 287), "b7l2": (287, 332), "b7l3": (845, 909), "b7l4": (910, 974)}
REF = {k: LD[k][-6][0] for k in LINES}
need = set(REF.values())
SVF, TFF = {}, {}
for i, (s, t) in enumerate(zip(rd("sv/v62.mp4"), rd("tf/v62.mp4"))):
    if i in need: SVF[i] = s.copy(); TFF[i] = t.copy()
    if i > max(need): break
GEO = {}
for k, (sv, no, da) in LINES.items():
    y0, y1 = BANDS[k]; f = REF[k]
    d = (np.abs(SVF[f][y0:y1].astype(int) - TFF[f][y0:y1].astype(int)).max(2) > 60).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    ys = np.where(d.sum(1) > 2)[0]; xs = np.where(d.sum(0) > 1)[0]
    iy0, iy1, ix0, ix1 = y0 + ys.min(), y0 + ys.max(), xs.min(), xs.max()
    box = k in BOX
    # size: Swedish text width at size s == measured ink width
    target = ix1 - ix0 + 1
    lo, hi = 8, 160
    for _ in range(30):
        mid = (lo + hi) / 2
        ww = seg_w(sv, mid, 0 if box else STROKE) + (2 * BOXPAD if box else 0)
        lo, hi = (mid, hi) if ww < target else (lo, mid)
    s = lo
    # Swedish ink top relative to baseline at size s -> baseline y
    fo = font(s * max(f_ for _, _, f_ in sv)); top_off = -min(font(s * f_).getbbox(t, anchor="ls", stroke_width=0 if box else STROKE)[1] for t, _, f_ in sv)
    base = iy0 + top_off if not box else None
    new = (no, da)[LI - 1]
    s2 = s
    while seg_w(new, s2, STROKE) + (2 * BOXPAD if box else 0) > 708: s2 *= 0.98
    GEO[k] = dict(s=s, s2=s2, ix0=int(ix0), ix1=int(ix1), iy0=int(iy0), iy1=int(iy1), base=base, cx=(ix0 + ix1) / 2)
    print(k, f"sv size {s:.1f} -> {s2:.1f}  ink x{ix0}-{ix1} y{iy0}-{iy1}", flush=True)
# --- per-line rendered images and per-frame state
IMG = {}
for k, (sv, no, da) in LINES.items():
    g = GEO[k]; new = (no, da)[LI - 1]; box = k in BOX
    im, edges, by = line_img(new, g["s2"], box)
    w, h = im.size
    x = int(round(g["cx"] - w / 2)); x = max(4, min(W - 4 - w, x))
    if box:
        y = int(round((g["iy0"] + g["iy1"]) / 2 - h / 2))
    else:
        y = int(round(g["base"] - by))
    IMG[k] = dict(im=np.array(im), edges=edges, x=x, y=y, box=box)
STATE = {}   # frame -> list of (k, progress or scale)
for k, rows in LD.items():
    g = GEO[k]; W0 = g["ix1"] - g["ix0"]
    st = START.get(k, 0)
    on = [r for r in rows if r[3] > 80 and r[0] >= st]
    if not on: continue
    first, last = on[0][0], on[-1][0]
    rmap = {r[0]: r for r in rows}; vmax = 0
    for f in range(first, last + 1):
        r = rmap.get(f)
        if r is None or r[1] < 0: continue
        if k in POP:
            v = max(0.3, (r[2] - r[1]) / W0)
        else:
            v = min(1.0, max(0.0, (r[2] - g["ix0"]) / W0))
            if r[3] < 80: v = 0
            if v > 0.92: v = 1.0
            vmax = max(vmax, v); v = vmax
        STATE.setdefault(f, []).append((k, v))
def paste(fr, rgba, x, y):
    h, w = rgba.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    a = rgba[y0 - y:y1 - y, x0 - x:x1 - x, 3:4].astype(np.float32) / 255
    c = rgba[y0 - y:y1 - y, x0 - x:x1 - x, :3][:, :, ::-1].astype(np.float32)
    fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - a) + c * a).astype(np.uint8)
def draw_line(fr, k, v):
    L = IMG[k]; im = L["im"]; h, w = im.shape[:2]
    if k in POP:
        sc = v; im2 = cv2.resize(im, (max(1, int(w * sc)), max(1, int(h * sc))), interpolation=cv2.INTER_AREA)
        paste(fr, im2, int(L["x"] + w / 2 - im2.shape[1] / 2), int(L["y"] + h / 2 - im2.shape[0] / 2)); return
    if v <= 0: return
    edges = L["edges"]; full = edges[-1]; x0e = (BOXPAD if L["box"] else 0) + 2 + STROKE
    lim = x0e + v * (full - x0e) + 1.5
    n = sum(1 for e in edges if e <= lim)
    if n == 0: return
    cut = int(np.ceil(edges[n - 1] + STROKE + 2 + (BOXPAD if L["box"] and n == len(edges) else 0)))
    if L["box"]:
        cut = int(min(w, x0e - BOXPAD + v * (w - (x0e - BOXPAD))))
        bx = np.zeros((h, cut, 4), np.uint8); bx[2:h - 2, :, :3] = 255; bx[2:h - 2, :, 3] = 255
        paste(fr, bx, L["x"], L["y"])
        sub = im[:, :cut].copy()
        # only whole characters
        ccut = int(np.ceil(edges[n - 1])) + 1
        sub[:, ccut:] = 0
        paste(fr, sub, L["x"], L["y"]); return
    paste(fr, im[:, :cut], L["x"], L["y"])
# --- sticker
def star(d, cx, cy, r, col):
    pts = []
    for j in range(8):
        a = j * np.pi / 4; rr = r if j % 2 == 0 else r * 0.28
        pts.append((cx + rr * np.sin(a), cy - rr * np.cos(a)))
    d.polygon(pts, fill=col)
def rot_text_band(canvas, cx, cy, bw, bh, angle, col, texts):
    """band rectangle with text lines, rotated by angle (deg, positive = counter-clockwise) around (cx,cy)"""
    tile = Image.new("RGBA", (bw, bh), col + (255,)); d = ImageDraw.Draw(tile)
    for (t, fo, tc, ty) in texts:
        d.text((bw / 2, ty), t, font=fo, fill=tc + (255,), anchor="mm")
    tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(tile, (int(cx - tile.size[0] / 2), int(cy - tile.size[1] / 2)))
def make_sticker():
    S = 2; R = 329; D = 2 * R
    big = Image.new("RGBA", (D * S, D * S), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    c = R * S
    n = 36
    for j in range(n):
        a0, a1 = 360 / n * j, 360 / n * (j + 1)
        d.pieslice([0, 0, D * S - 1, D * S - 1], a0, a1, fill=(232, 232, 227, 255) if j % 2 == 0 else (210, 210, 205, 255))
    d.ellipse([0, 0, D * S - 1, D * S - 1], outline=(188, 188, 184, 255), width=3 * S)
    T = {"no": ("BEGRENSET", "SALG", "Kjøp to for", "40 % RABATT", "PLUSS fri frakt!"),
         "da": ("BEGRÆNSET", "UDSALG", "Køb to for", "40 % RABAT", "PLUS fri fragt!")}[LANG]
    def fit(t, f, w_target, maxw):
        lo, hi = 10, 400
        for _ in range(30):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if ImageFont.truetype(f, int(mid)).getlength(t) < w_target else (lo, mid)
        sz = lo
        while ImageFont.truetype(f, int(sz)).getlength(t) > maxw: sz *= 0.98
        return ImageFont.truetype(f, int(sz))
    # sizes calibrated on the Swedish words (ink widths measured on frame 1040)
    fb = fit("BEGRÄNSAD", FX, 412 * S, 1e9); fb = ImageFont.truetype(FX, int(fb.size)); 
    while fb.getlength(T[0]) > 440 * S: fb = ImageFont.truetype(FX, int(fb.size * 0.98))
    d.text((c - 2 * S, c - 235 * S), T[0], font=fb, fill=(60, 59, 57, 255), anchor="mm")
    fr = fit("REA", FB, 318 * S, 1e9)
    while fr.getlength(T[1]) > 520 * S: fr = ImageFont.truetype(FB, int(fr.size * 0.98))
    d.text((c, c - 108 * S), T[1], font=fr, fill=(236, 192, 78, 255), anchor="mm", stroke_width=6 * S, stroke_fill=(52, 52, 50, 255))
    for (dx, dy, r) in [(230, -220, 24), (-215, -115, 18), (-178, -82, 9), (195, -110, 11)]:
        star(d, c + dx * S, c + dy * S, r * S, (236, 192, 78, 255))
    f1 = fit("Köp två för", FX, 300 * S, 1e9); f1 = ImageFont.truetype(FX, int(f1.size))
    f2 = fit("40 % RABATT", FX, 475 * S, 1e9); f2 = ImageFont.truetype(FX, int(f2.size))
    while f2.getlength(T[3]) > 500 * S: f2 = ImageFont.truetype(FX, int(f2.size * 0.98))
    bw = int(max(545 * S, max(f1.getlength(T[2]), f2.getlength(T[3])) + 70 * S)); bh = 148 * S
    rot_text_band(big, c - 33 * S, c + 84 * S, bw, bh, 2.6, (233, 198, 86),
                  [(T[2], f1, (52, 52, 50), 50 * S), (T[3], f2, (214, 58, 64), 106 * S)])
    f3 = fit("PLUS fri frakt!", FX, 345 * S, 1e9); f3 = ImageFont.truetype(FX, int(f3.size))
    gw = int(max(405 * S, f3.getlength(T[4]) + 60 * S))
    rot_text_band(big, c + 22 * S, c + 197 * S, gw, 86 * S, 2.0, (108, 108, 106), [(T[4], f3, (240, 206, 112), 43 * S)])
    # clip to the disc
    m = Image.new("L", big.size, 0); ImageDraw.Draw(m).ellipse([0, 0, D * S - 1, D * S - 1], fill=255)
    big.putalpha(Image.fromarray(np.minimum(np.array(big)[:, :, 3], np.array(m))))
    return np.array(big.resize((D, D), Image.LANCZOS))
STK = make_sticker(); Image.fromarray(STK).save(f"v62w/sticker_{LANG}.png")
SC = json.load(open("v62w/scan.json"))
CEN = {}
for i in range(1020, 1080):
    b = max(SC[i], key=lambda x: x[4]); CEN[i] = ((b[2] + b[3]) / 2, (b[0] + b[1]) / 2)
vy = (CEN[1025][1] - CEN[1020][1]) / 5
for i in range(1016, 1020): CEN[i] = (CEN[1020][0], CEN[1020][1] + (i - 1020) * vy)
ALPHA = {1016: 0.05, 1017: 0.3, 1018: 0.6, 1019: 0.88}
def spindle_mask(cx, cy):
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (int(cx + 7.5), int(cy - 128)), 16, 255, -1)
    cv2.rectangle(m, (int(cx - 15.5), int(cy - 120)), (int(cx + 30.5), int(cy - 9)), 255, -1)
    cv2.ellipse(m, (int(cx + 7.5), int(cy - 18)), (48, 31), 0, 0, 360, 255, -1)
    return cv2.GaussianBlur(m, (5, 5), 0).astype(np.float32)[:, :, None] / 255
# --- render
enc = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24000/1001","-i","-",
                        "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv420p",OUT], stdin=subprocess.PIPE)
for i, t in enumerate(rd("tf/v62.mp4")):
    fr = t.copy()
    if i in CEN:
        cx, cy = CEN[i]; a = ALPHA.get(i, 1.0)
        rg = STK.copy(); rg[:, :, 3] = (rg[:, :, 3] * a).astype(np.uint8)
        paste(fr, rg, int(round(cx - 329)), int(round(cy - 329)))
        sm = spindle_mask(cx, cy) * a
        fr = (fr * (1 - sm) + t * sm).astype(np.uint8)
    for k, v in STATE.get(i, []): draw_line(fr, k, v)
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print("frames", i + 1)
