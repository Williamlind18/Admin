"""Ad 11 FÖRE/EFTER labels (white italic Montserrat ExtraBold, black outline, frames 9603-9678 = 320.1-322.633 s):
per frame inpaint the word boxes and write FØR / ETTER (no) or FØR / EFTER (da; EFTER is left as it is).
usage: fe11.py LANG -> stl/11/ov/FE_LANG/seq/%04d.png + spec.json"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
lang = sys.argv[1]
F = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
SRC = "sv/11_video40.mp4"; FPS = 30.0; W, H = 720, 1280; F0, F1 = 9603, 9679
WORDS = [((126, 893, 233, 934), "FØR"), ((492, 899, 615, 934), "ETTER" if lang == "no" else None)]
def word_layer(text, cx, base, cap=21):
    s = 10
    while True:
        f = ImageFont.truetype(F, s + 1); b = f.getbbox("H")
        if b[3] - b[1] > cap: break
        s += 1
    f = ImageFont.truetype(F, s)
    big = Image.new("RGBA", (400, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.text((200 + 2, 80 + 2), text, font=f, fill=(0, 0, 0, 110), anchor="ms", stroke_width=3, stroke_fill=(0, 0, 0, 110))   # shadow
    d.text((200, 80), text, font=f, fill=(255, 255, 255, 255), anchor="ms", stroke_width=3, stroke_fill=(0, 0, 0, 255))
    big = big.transform(big.size, Image.AFFINE, (1, 0.21, -0.21 * 80, 0, 1, 0), resample=Image.BICUBIC)   # italic shear
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(big, (int(round(cx - 200)), int(round(base - 80))))
    return np.array(out)
od = f"stl/11/ov/FE_{lang}/seq"; os.makedirs(od, exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{F0 / FPS:.4f}", "-i", SRC, "-frames:v", str(F1 - F0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
layers = [word_layer(t, (b[0] + b[2]) / 2, 926) if t else None for b, t in WORDS]
for i in range(F1 - F0):
    f = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
    rgba = np.zeros((H, W, 4), np.uint8)
    for (b, t), lay in zip(WORDS, layers):
        if t is None: continue
        x0, y0, x1, y1 = b; m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = 1
        Y0, Y1 = y0 - 30, y1 + 30
        fill = cv2.inpaint(np.ascontiguousarray(f[Y0:Y1]), m[Y0:Y1], 9, cv2.INPAINT_TELEA)
        rgba[y0:y1, x0:x1, :3] = fill[y0 - Y0:y1 - Y0, x0:x1]; rgba[y0:y1, x0:x1, 3] = 255
        a = lay[..., 3:4].astype(np.float32) / 255
        rgba[..., :3] = (rgba[..., :3] * (1 - a) + lay[..., :3] * a).astype(np.uint8)
        rgba[..., 3] = np.maximum(rgba[..., 3], lay[..., 3])
    Image.fromarray(rgba).save(f"{od}/{i:04d}.png")
json.dump(dict(items=[dict(kind="seq", pattern=f"FE_{lang}/seq/%04d.png", n=F1 - F0, t0=round(F0 / FPS, 3), t1=round(F1 / FPS, 3))]), open(f"{od}/spec.json", "w"))
print("fe11", lang)
