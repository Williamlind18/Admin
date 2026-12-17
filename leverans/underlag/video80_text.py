#!/usr/bin/env python3
"""Swedish offer text for video80's end shot (frames 1606-1686), in the style of the original's
"Buy 2 Get 2 Free / + Free Shipping / 60-Day Money-Back Guarantee": Open Sans Bold, white with yellow
highlights, a soft drop shadow and a cyan glow, growing from 79 % to 100 % around (360, 297) with a small bounce,
the third line turning from grey to white, and twinkling sparkles while the glow peaks.
Lines: "Köp 2 och få" (2 in yellow) / "40 % rabatt" (yellow) / "30 dagars pengarna-tillbaka-garanti".
Usage: text80.py IN_SEG.mp4 (frames 1606-1686) OUT_SEG.mp4 [--png 1606,1640,1686]
"""
import argparse, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--png", default="")
a = ap.parse_args()
PNG = {int(x) for x in a.png.split(",") if x}
W, H, F0, F1, SS = 720, 1280, 1606, 1686, 2
CX, CY = 360, 297
FONT = "fonts/OpenSans.ttf"


def font(size, var="Bold"):
    f = ImageFont.truetype(FONT, int(round(size * SS)))
    f.set_variation_by_name(var)
    return f


WHITE, YELLOW, GREY = (255, 255, 255), (255, 222, 58), (206, 206, 206)
S12 = 90.0                    # L1/L2: ExtraBold, as heavy and tall as the original's lines
while max(font(S12, "ExtraBold").getlength(t) for t in ("Köp 2 och få", "40 % rabatt")) / SS > 600:
    S12 -= 1
f12 = font(S12, "ExtraBold")
s3 = 38.0
while font(s3, "ExtraBold").getlength("30 dagars pengarna-tillbaka-garanti") / SS > 650:
    s3 -= 0.5
f3 = font(s3, "ExtraBold")
LINES = [  # (segments, font, cap top y at full size)
    ([("Köp ", WHITE), ("2", YELLOW), (" och få", WHITE)], f12, 178),
    ([("40 % rabatt", YELLOW)], f12, 278),
    ([("30 dagars pengarna-tillbaka-garanti", None)], f3, 372),   # None: grey -> white over time
]


def layers():
    """Full-size (x2) masks: fill colour, the third line's mask, and the text alpha for shadow/glow."""
    fill = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
    alpha = Image.new("L", (W * SS, H * SS), 0)
    l3 = Image.new("L", (W * SS, H * SS), 0)
    df, da, d3 = ImageDraw.Draw(fill), ImageDraw.Draw(alpha), ImageDraw.Draw(l3)
    for segs, f, cap_top in LINES:
        total = sum(f.getlength(t) for t, _ in segs)
        x = CX * SS - total / 2
        y = cap_top * SS - f.getbbox("H")[1]
        for t, colr in segs:
            df.text((x, y), t, font=f, fill=colr or WHITE)
            da.text((x, y), t, font=f, fill=255)
            if colr is None:
                d3.text((x, y), t, font=f, fill=255)
            x += f.getlength(t)
    fill = np.asarray(fill, np.float32)
    al = np.asarray(alpha, np.float32) / 255
    # a slight top-to-bottom shade inside the letters, like the original
    shade = np.linspace(1.0, 0.92, H * SS, dtype=np.float32)[:, None, None]
    fill = fill * shade
    return fill, al, np.asarray(l3, np.float32) / 255


FILL, AL, L3 = layers()
GLOW = cv2.GaussianBlur(AL, (0, 0), 6 * SS)
GLOW2 = cv2.GaussianBlur(AL, (0, 0), 2.2 * SS)
SHADOW = cv2.GaussianBlur(np.roll(AL, 3 * SS, axis=0), (0, 0), 3 * SS)

# sparkle spots on the glow's edge (full-size coords)
rng = np.random.default_rng(8)
ey, ex = np.where((GLOW2 > 0.05) & (GLOW2 < 0.25))
pick = rng.choice(len(ex), 46, replace=False)
SPARKS = [(ex[i] / SS, ey[i] / SS, rng.integers(1624, 1662), rng.uniform(2.5, 6.0)) for i in pick]

KEYS = [(1606, 0.79), (1609, 0.86), (1612, 0.91), (1616, 0.885), (1620, 0.86), (1635, 0.94), (1650, 0.965), (1686, 1.0)]


def scale(f):
    xs, ys = zip(*KEYS)
    return float(np.interp(f, xs, ys))


def ramp(f, a0, a1):
    return float(np.clip((f - a0) / (a1 - a0), 0, 1))


def warp(img, s):
    """Scale a full-size (x2) layer by s about (CX, CY) into the 720x1280 frame."""
    k = s / SS
    M = np.float32([[k, 0, CX - CX * SS * k], [0, k, CY - CY * SS * k]])
    flags = cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR
    return cv2.warpAffine(img, M, (W, H), flags=flags)


n = W * H * 3
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
CYAN = np.array([60, 185, 255], np.float32)
f = F0
while True:
    b = dec.stdout.read(n)
    if len(b) < n: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    s = scale(f)
    al, fill, l3 = warp(AL, s), warp(FILL, s), warp(L3, s)
    glow, glow2, sh = warp(GLOW, s), warp(GLOW2, s), warp(SHADOW, s)
    # the third line starts grey and turns white with the glow
    t3 = ramp(f, 1626, 1640)
    grey = np.array(GREY, np.float32)
    fill = fill * (1 - l3[..., None]) + (grey * (1 - t3) + fill * t3) * l3[..., None]
    g_main = 0.12 + 0.38 * ramp(f, 1614, 1632) - 0.18 * ramp(f, 1652, 1670)       # peaks 1632-1652, settles
    g_l3 = 0.08 + 0.42 * t3
    gl = np.clip(glow * 1.3, 0, 1) * (g_main * (1 - l3) + g_l3 * l3)
    out = fr * (1 - (np.clip(sh * 1.4, 0, 1) * 0.62)[..., None])                     # drop shadow
    out = out * (1 - gl[..., None]) + CYAN * gl[..., None]                            # cyan glow
    rim = np.clip(glow2 * 2.2, 0, 1) * (0.25 + 0.35 * ramp(f, 1616, 1632))
    out = out * (1 - rim[..., None] * 0.55) + np.array([120, 205, 255], np.float32) * rim[..., None] * 0.55
    out = out * (1 - al[..., None]) + fill * al[..., None]
    # sparkles: four-point stars that twinkle for ~7 frames
    if 1622 <= f <= 1668:
        lay = Image.new("L", (W, H), 0); d = ImageDraw.Draw(lay)
        for x, y, born, r in SPARKS:
            age = f - born
            if 0 <= age <= 7:
                k = np.sin(np.pi * age / 7)
                px, py = CX + (x - CX) * s, CY + (y - CY) * s
                rr = r * k
                d.line((px - rr, py, px + rr, py), fill=int(255 * k), width=1)
                d.line((px, py - rr, px, py + rr), fill=int(255 * k), width=1)
                d.ellipse((px - 1.2, py - 1.2, px + 1.2, py + 1.2), fill=int(255 * k))
        sp = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 0.6)[..., None]
        out = out * (1 - sp) + np.array([235, 250, 255], np.float32) * sp
    out = np.clip(out, 0, 255).astype(np.uint8)
    if f in PNG:
        cv2.imwrite(f"text80_{f}.png", out[..., ::-1])
    enc.stdin.write(out.tobytes())
    f += 1
dec.stdout.close(); dec.terminate(); dec.wait()
enc.stdin.close(); enc.wait()
print("done", f - F0, "frames; line 3 size", s3)
