#!/usr/bin/env python3
"""Swedish version of the original's serif question before the end shot ("What if your laundry / smelled like...
nothing at all?"): "Tänk om din tvätt / luktade… ingenting alls?" in Playfair Display (the original's look),
cream white, same size, place and fade-in (frames 1569-1597, measured from the original's text contrast).
Usage: q80.py IN.mp4 (frames from 1539, text removed) OUT.mp4 [--png 1580,1600]"""
import argparse, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--png", default="")
a = ap.parse_args(); PNG = {int(x) for x in a.png.split(",") if x}
W, H, OFF, SS = 720, 1280, 1539, 3
CONTRAST = {1566: 30.6, 1567: 29.1, 1568: 28.3, 1569: 29.4, 1570: 35.2, 1571: 42.3, 1572: 49.9, 1573: 53.9, 1574: 58.7,
            1575: 63.0, 1576: 67.4, 1577: 70.4, 1578: 73.6, 1579: 76.8, 1580: 80.1, 1581: 83.1, 1582: 86.1, 1583: 89.1,
            1584: 92.2, 1585: 94.9, 1586: 96.2, 1587: 98.9, 1588: 101.2, 1589: 103.8, 1590: 105.6, 1591: 106.8,
            1592: 108.1, 1593: 109.2, 1594: 109.6, 1595: 110.3, 1596: 110.8, 1597: 111.2}
alpha_of = lambda f: 0.0 if f < 1566 else float(np.clip((CONTRAST.get(f, 111.8) - 31.0) / (111.8 - 31.0), 0, 1))
font = ImageFont.truetype("fonts/PlayfairDisplay.ttf", 37 * SS); font.set_variation_by_name("Regular")
L = Image.new("L", (W * SS, H * SS), 0); d = ImageDraw.Draw(L)
for text, base in (("Tänk om din tvätt", 174), ("luktade… ingenting alls?", 215)):
    w = font.getlength(text)
    d.text((360 * SS - w / 2, base * SS), text, font=font, fill=255, anchor="ls")
M = cv2.resize(np.asarray(L, np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
SH = cv2.GaussianBlur(np.roll(M, 2, axis=0), (0, 0), 3)
COL = np.array([242, 232, 218], np.float32)
n = W * H * 3
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
f = OFF
while True:
    b = dec.stdout.read(n)
    if len(b) < n: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    al = alpha_of(f)
    if al > 0:
        m = M * al
        fr = fr * (1 - (SH * 0.22 * al)[..., None])
        fr = fr * (1 - m[..., None]) + COL * m[..., None]
    out = np.clip(fr, 0, 255).astype(np.uint8)
    if f in PNG: cv2.imwrite(f"q80_{f}.png", out[..., ::-1])
    enc.stdin.write(out.tobytes()); f += 1
dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
print("done", f - OFF, "frames")
