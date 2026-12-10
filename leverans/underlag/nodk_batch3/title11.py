"""Ad 11 glowing title SYREBASERAT / BLEKMEDEL (frames 3852-4000, animated move-up 3889-3913): per frame, find the two
text bands, inpaint them and draw the new title (italic Montserrat ExtraBold, pale fill, navy outline, blue glow).
usage: title11.py LANG BASE.mp4 -> stl/11/ov/TI_LANG/seq + spec.json"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
lang, base = sys.argv[1], sys.argv[2]
F = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
L1, L2 = {"no": ("OKSYGENBASERT", "BLEKEMIDDEL"), "da": ("ILTBASERET", "BLEGEMIDDEL")}[lang]
FPS = 30.0; W, H = 720, 1280; F0, F1, FREF = 3852, 4001, 3890
_b = ImageFont.truetype(F, 200).getbbox("H"); CAPR = (_b[3] - _b[1]) / 200
def bands_of(f, th=200):
    b = f[150:800].min(axis=2) > th
    rr = np.where(b.sum(1) > 30)[0]; out = []
    if len(rr):
        s = p = rr[0]
        for q in rr[1:]:
            if q > p + 6: out.append((s + 150, p + 150)); s = q
            p = q
        out.append((s + 150, p + 150))
    out = [x for x in out if x[1] - x[0] >= 8][:2]
    res = []
    for y0, y1 in out:
        cols = np.where(b[y0 - 150:y1 - 150 + 1].sum(0) > 0)[0]
        res.append((int(cols.min()), int(y0), int(cols.max()), int(y1)))
    return res
def text_layer(text, cap, cx, cy):
    s = cap / CAPR
    while ImageFont.truetype(F, s).getlength(text) * 1.0 > 660: s *= 0.97
    fn = ImageFont.truetype(F, s)
    big = Image.new("L", (W, H), 0); d = ImageDraw.Draw(big)
    d.text((cx, cy), text, font=fn, fill=255, anchor="mm")
    stroke = Image.new("L", (W, H), 0); ImageDraw.Draw(stroke).text((cx, cy), text, font=fn, fill=255, anchor="mm", stroke_width=3, stroke_fill=255)
    sh = (1, 0.21, -0.21 * cy, 0, 1, 0)   # italic shear around the line centre
    big = big.transform(big.size, Image.AFFINE, sh, resample=Image.BICUBIC)
    stroke = stroke.transform(stroke.size, Image.AFFINE, sh, resample=Image.BICUBIC)
    glow = stroke.filter(ImageFilter.GaussianBlur(9))
    return np.array(big).astype(np.float32) / 255, np.array(stroke).astype(np.float32) / 255, np.array(glow).astype(np.float32) / 255
od = f"stl/11/ov/TI_{lang}/seq"; os.makedirs(od, exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{F0 / FPS:.4f}", "-i", base, "-frames:v", str(F1 - F0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
frames = [np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3) for _ in range(F1 - F0)]
ref = bands_of(frames[FREF - F0]); last = bands_of(frames[FREF - F0 - 1], 120); refb = np.mean([frames[FREF - F0][y0:y1, x0:x1].mean() for x0, y0, x1, y1 in ref])
for i, f in enumerate(frames):
    n = F0 + i
    bs = bands_of(f) if n >= FREF else bands_of(f, 120)
    if len(bs) < 2: bs = last
    last = bs
    fade = 1.0 if n >= FREF else float(np.clip(np.mean([f[y0:y1, x0:x1].mean() for x0, y0, x1, y1 in bs]) / refb, 0, 1)) ** 1.5
    m = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in bs: m[max(0, y0 - 16):y1 + 17, max(0, x0 - 20):x1 + 21] = 1
    ys, xs = np.where(m); Y0, Y1 = max(0, ys.min() - 20), min(H, ys.max() + 21)
    fill = cv2.inpaint(np.ascontiguousarray(f[Y0:Y1]), m[Y0:Y1], 9, cv2.INPAINT_TELEA)
    out = np.zeros((H, W, 4), np.float32)
    out[Y0:Y1, :, :3][m[Y0:Y1] > 0] = fill[m[Y0:Y1] > 0]; out[..., 3][m > 0] = 255
    for (x0, y0, x1, y1), t in zip(bs, (L1, L2)):
        a, s_, g = text_layer(t, y1 - y0 + 1, (x0 + x1) / 2, (y0 + y1) / 2)
        for lay, col, k in ((g, (165, 195, 255), 0.6), (s_, (28, 38, 72), 1.0), (a, (228, 235, 252), 1.0)):
            al = (lay * k * fade)[..., None]
            out[..., :3] = out[..., :3] * (1 - al) + np.array(col, np.float32) * al
            out[..., 3] = np.maximum(out[..., 3], al[..., 0] * 255)
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f"{od}/{i:04d}.png")
json.dump(dict(items=[dict(kind="seq", pattern=f"TI_{lang}/seq/%04d.png", n=F1 - F0, t0=round(F0 / FPS, 3), t1=round(F1 / FPS, 3))]), open(f"{od}/spec.json", "w"))
print("title11", lang, F1 - F0)
