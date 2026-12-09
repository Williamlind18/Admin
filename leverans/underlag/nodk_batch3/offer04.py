"""Ad 04 offer graphic (KÖP 2 / FÅ 2 GRATIS / fri frakt / Fyra paket / 30 dagars pengarna- / tillbaka-garanti,
white Montserrat ExtraBold over defocused footage, frames 1892-2023): per frame, inpaint the Swedish lines that differ
(mask = the Swedish line rendered at its measured size/baseline, dilated) and write the new line in the same place.
Output: stl/04/ov/OF_LANG/seq/%04d.png + spec.json (overlay_bake). usage: offer04.py LANG"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
lang = sys.argv[1]
F = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
SRC = "clean/04_video29_clean.mp4"; FPS = 24000 / 1001; W, H = 1080, 1920
F0, F1 = 1892, 2024
# (swedish, size, baseline, cx, first frame, {lang: new})
LINES = [("KÖP 2", 101, 663, 541, 1892, {"no": "KJØP 2", "da": "KØB 2"}),
         ("fri frakt", 43, 872, 539.5, 1930, {"no": None, "da": "fri fragt"}),
         ("Fyra paket", 51, 985, 540, 1964, {"no": "Fire pakker", "da": "Fire pakker"}),
         ("30 dagars pengarna-", 55, 1048, 540, 1964, {"no": "30 dagers pengene-", "da": "30 dages pengene-"}),
         ("tillbaka-garanti", 55.5, 1113, 539.5, 1964, {"no": "tilbake-garanti", "da": "tilbage-garanti"})]
def glyphs(txt, s, B, cx):
    im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).text((cx, B), txt, font=ImageFont.truetype(F, float(s)), fill=255, anchor="ms")
    return np.array(im)
od = f"stl/04/ov/OF_{lang}/seq"; os.makedirs(od, exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{F0 / FPS:.4f}", "-i", SRC, "-frames:v", str(F1 - F0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
Y0, Y1 = 540, 1140
for i in range(F1 - F0):
    n = F0 + i
    f = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
    act = [L for L in LINES if n >= L[4] and L[5][lang]]
    rgba = np.zeros((H, W, 4), np.uint8)
    if act:
        er = np.zeros((H, W), np.uint8)
        for sv, s, B, cx, _, new in act:
            er |= (glyphs(sv, s, B, cx) > 20).astype(np.uint8)
        er = cv2.dilate(er, np.ones((7, 7), np.uint8))
        crop = np.ascontiguousarray(f[Y0:Y1]); m = er[Y0:Y1]
        fill = cv2.inpaint(crop, m, 7, cv2.INPAINT_TELEA)
        rgba[Y0:Y1][m > 0, :3] = fill[m > 0]; rgba[Y0:Y1][m > 0, 3] = 255
        txt = np.zeros((H, W), np.float32)
        for sv, s, B, cx, _, new in act:
            txt = np.maximum(txt, glyphs(new[lang], s, B, cx).astype(np.float32) / 255)
        a = txt[..., None]
        rgba[..., :3] = (rgba[..., :3] * (1 - a) + 254 * a).astype(np.uint8)
        rgba[..., 3] = np.maximum(rgba[..., 3], (txt * 255).astype(np.uint8))
    Image.fromarray(rgba).save(f"{od}/{i:04d}.png")
json.dump(dict(items=[dict(kind="seq", pattern=f"OF_{lang}/seq/%04d.png", n=F1 - F0, t0=round(F0 / FPS, 3), t1=round(F1 / FPS, 3))]), open(f"{od}/spec.json", "w"))
print("offer04", lang, F1 - F0, "frames")
