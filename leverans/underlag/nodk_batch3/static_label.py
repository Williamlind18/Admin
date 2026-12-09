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
# size: total ink height of the Swedish block / its height at size 100
blk = ir[-1] - ir[0] + 1 if len(ir) else (by1 - by0) * 0.4
lh100 = bb("ÅÄÖ", f100)[1] if any(c in sv for c in "ÅÄÖ") else bb("H", f100)[1]
nlines = len(svl)
gap = 0.35
size = 100 * blk / (lh100 * (nlines + gap * (nlines - 1)))
ic = np.where(ink.any(0))[0]
wsv = (ic[-1] - ic[0] + 1) if len(ic) else (bx1 - bx0) * 0.7
size_w = min(100 * wsv / bb(s, f100)[0] for s in svl) if svl else size
size = min(size, size_w * 1.05)
if "--size" in sys.argv: size = float(sys.argv[sys.argv.index("--size") + 1])
bwid, bhei = bx1 - bx0 + 2 * pad, by1 - by0 + 2 * pad
while max(bb(s, ImageFont.truetype(FONT, int(size)))[0] for s in nl) > 0.88 * bwid * 1.3:
    size *= 0.97
need = max(bb(s, ImageFont.truetype(FONT, int(size)))[0] for s in nl) / 0.86
bwid = max(bwid, int(need))
cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
d.rounded_rectangle((cx - bwid / 2, cy - bhei / 2, cx + bwid / 2, cy + bhei / 2), rad * min(bwid, bhei), fill=(255, 255, 255, 255))
f = ImageFont.truetype(FONT, int(size))
lh = bb("H", f)[1]; tot = lh * len(nl) + gap * lh * (len(nl) - 1)
for i, s in enumerate(nl):
    w_, h_, l_, t_ = bb(s, f)
    yc = cy - tot / 2 + lh / 2 + i * lh * (1 + gap)
    d.text((cx - w_ / 2 - l_, yc - bb("H", f)[1] / 2 - bb("H", f)[3]), s, font=f, fill=(0, 0, 0, 255))
img.save(out)
print(out, "box", int(bx0), int(by0), int(bx1), int(by1), "size", round(size, 1))
