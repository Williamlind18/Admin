#!/usr/bin/env python3
"""Static white label in a new language, same box and text size as the Swedish one in a reference frame.
usage: static_label.py VIDEO T_REF x0,y0,x1,y1 "SV1|SV2" "NEW1|NEW2" OUT.png [--pad 4] [--radius 0.18]
The Swedish box = largest pure-white (V>=246, S<=14) component in the ROI. Writes a full-frame RGBA PNG."""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
src, t, roi, sv, new, out = sys.argv[1:7]
pad = int(sys.argv[sys.argv.index("--pad") + 1]) if "--pad" in sys.argv else 4
rad = float(sys.argv[sys.argv.index("--radius") + 1]) if "--radius" in sys.argv else 0.18
x0, y0, x1, y1 = map(int, roi.split(","))
b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", t, "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
fr = cv2.imdecode(np.frombuffer(b, np.uint8), 1); H, W = fr.shape[:2]
hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
wm = ((hsv[..., 2] >= 246) & (hsv[..., 1] <= 14)).astype(np.uint8)
m = np.zeros_like(wm); m[y0:y1, x0:x1] = wm[y0:y1, x0:x1]
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
j = max(range(1, n), key=lambda j: st[j][4])
L = cv2.morphologyEx((lab == j).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
ff = L.copy(); hmask = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, hmask, (0, 0), 1)
L = L | (1 - ff)  # fill holes
bx0, by0, bw, bh = cv2.boundingRect(L); bx1, by1 = bx0 + bw, by0 + bh
gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
inner = cv2.erode(L, np.ones((13, 13), np.uint8)).astype(bool)
ink = (gray < 110) & inner
ink = ink[by0:by1, bx0:bx1]
ir = np.where(ink.sum(1) > 0)[0]
svl, nl = sv.split("|"), new.split("|")
f100 = ImageFont.truetype(FONT, 100)
def bb(s, f): l, tt, r, bt = f.getbbox(s); return r - l, bt - tt, l, tt
# ink bands (text lines) inside the Swedish box; merge accent rows into the line below
bands, cur = [], []
for r in ir:
    if cur and r - cur[-1] > 2: bands.append(cur); cur = []
    cur.append(r)
if cur: bands.append(cur)
merged = []
for b_ in bands:
    if merged and len(merged[-1]) < 0.45 * len(b_) and b_[0] - merged[-1][-1] < 0.8 * len(b_):
        merged[-1] = merged[-1] + b_
    else:
        merged.append(b_)
bands = merged
if len(bands) != len(svl) and len(ir):
    top, bot = ir[0], ir[-1]; step = (bot - top + 1) / len(svl)
    bands = [[int(top + k * step + 0.15 * step), int(top + (k + 1) * step - 0.15 * step)] for k in range(len(svl))]
layout = []
for b_, svt, nt in zip(bands, svl, nl):
    cols = np.where(ink[b_[0]:b_[-1] + 1].any(0))[0]
    hh = b_[-1] - b_[0] + 1
    ref = svt if svt.strip() else "H"
    sz_h = 100 * hh / bb(ref, f100)[1]
    sz_w = 100 * (cols[-1] - cols[0] + 1) / bb(ref, f100)[0] if len(cols) else sz_h
    sz = min(sz_h, sz_w) if abs(sz_h - sz_w) / max(sz_w, 1) > 0.12 else (sz_h + sz_w) / 2
    layout.append(dict(text=nt, size=sz, cy=by0 + (b_[0] + b_[-1]) / 2))
szs = [L_["size"] for L_ in layout]
if len(szs) > 1 and max(szs) / min(szs) < 1.3:
    med = float(np.median(szs))
    for L_ in layout: L_["size"] = med
if "--size" in sys.argv:
    for L_ in layout: L_["size"] = float(sys.argv[sys.argv.index("--size") + 1])
bwid, bhei = bx1 - bx0 + 2 * pad, by1 - by0 + 2 * pad
maxw = min(1.3 * bwid, 0.94 * W)
for L_ in layout:
    while bb(L_["text"], ImageFont.truetype(FONT, int(L_["size"])))[0] > 0.9 * maxw: L_["size"] *= 0.97
need = max(bb(L_["text"], ImageFont.truetype(FONT, int(L_["size"])))[0] for L_ in layout) / 0.88
bwid = int(min(max(bwid, need), W))
cx = (bx0 + bx1) / 2; cy = (by0 + by1) / 2
cx = min(max(cx, bwid / 2), W - bwid / 2)
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
d.rounded_rectangle((cx - bwid / 2, cy - bhei / 2, cx + bwid / 2, cy + bhei / 2), rad * min(bwid, bhei), fill=(255, 255, 255, 255))
for L_ in layout:
    f = ImageFont.truetype(FONT, int(L_["size"]))
    w_, h_, l_, t_ = bb(L_["text"], f)
    hH, tH = bb("H", f)[1], bb("H", f)[3]
    d.text((cx - w_ / 2 - l_, L_["cy"] - hH / 2 - tH), L_["text"], font=f, fill=(0, 0, 0, 255))
img.save(out)
print(out, "box", int(bx0), int(by0), int(bx1), int(by1), "sizes", [round(L_["size"], 1) for L_ in layout])
