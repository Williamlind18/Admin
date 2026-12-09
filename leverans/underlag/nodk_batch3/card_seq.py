"""Per-frame overlay for an animated (zooming) white text card: measures the card box in every frame and
draws a white rounded card with new text at the same relative layout. Writes OUT/%04d.png + OUT/spec.json
(overlay_bake format).

card_seq.py VIDEO F0 F1 "LINE1|LINE2" OUT --seed 360,320 --rel 0.418,0.577 --cap 0.072
   [--fixed T_FROM:x0,y0,x1,y1@x0,y0,x1,y1]  (from frame T_FROM on: geometry interpolated between two boxes)
   [--aspect 0.96] [--bar 598] [--pad 3] [--radius 0.035]
F0/F1 are frame numbers (F1 exclusive). Lines are centred at rel*h, cap height = cap*w (as measured on the
original card); a line wider than 0.86*w shrinks."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
src, f0, f1, text, od = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
def opt(k, d):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
sx, sy = map(int, opt("--seed", "360,320").split(","))
rel = [float(v) for v in opt("--rel", "0.418,0.577").split(",")]
cap = float(opt("--cap", "0.072")); aspect = float(opt("--aspect", "0.96")); bar = int(opt("--bar", "598"))
pad = int(opt("--pad", "3")); radius = float(opt("--radius", "0.035"))
fixed = None
if "--fixed" in sys.argv:
    a, b = opt("--fixed", "").split(":")
    k0, k1 = b.split("@")
    fixed = (int(a), [int(v) for v in k0.split(",")], [int(v) for v in k1.split(",")])
lines = text.split("|")
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height,r_frame_rate", "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; n_, d_ = o["r_frame_rate"].split("/"); fps = float(n_) / float(d_)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f0 / fps:.4f}", "-i", src, "-frames:v", str(f1 - f0),
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8)[: (f1 - f0) * W * H * 3].reshape(-1, H, W, 3)

def run(v, i):
    a = i
    while a > 0 and v[a - 1]: a -= 1
    b = i
    while b < len(v) - 1 and v[b + 1]: b += 1
    return a, b

# cap height of Montserrat ExtraBold per px of font size
_f = ImageFont.truetype(FONT, 200); _b = _f.getbbox("H"); capr = (_b[3] - _b[1]) / 200
os.makedirs(od, exist_ok=True); boxes = []
for i in range(len(fr)):
    f = f0 + i
    if fixed and f >= fixed[0]:
        t = (f - fixed[0]) / max(1, (f1 - 1 - fixed[0]))
        x0, y0, x1, y1 = [round(p + (q - p) * t) for p, q in zip(fixed[1], fixed[2])]
    else:
        m = fr[i].min(axis=2) > 228
        x0, x1 = run(m[sy], sx)
        y0, y1 = run(m[:, x0 + 14], sy)
        if y1 > bar:  # merged with the caption bar: estimate the bottom from the width
            y1 = min(y1, y0 + round(aspect * (x1 - x0)))
    boxes.append((x0, y0, x1, y1))
    w, h = x1 - x0, y1 - y0
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 - pad, y0 - pad, x1 + pad, y1 + pad), radius=max(2, radius * w), fill=(255, 255, 255, 255))
    size = cap * w / capr
    for L in lines:
        while ImageFont.truetype(FONT, max(1, int(size))).getlength(L) > 0.86 * w: size *= 0.97
    fnt = ImageFont.truetype(FONT, max(1, int(round(size))))
    cx = (x0 + x1) / 2
    for L, r in zip(lines, rel):
        bb = fnt.getbbox(L); hb = fnt.getbbox("H")
        tw = bb[2] - bb[0]; cy = y0 + r * h
        d.text((cx - tw / 2 - bb[0], cy - (hb[3] - hb[1]) / 2 - hb[1]), L, font=fnt, fill=(0, 0, 0, 255))
    im.save(f"{od}/{i:04d}.png")
rel_ = os.path.relpath(od, os.path.dirname(os.path.dirname(od)))
json.dump(dict(items=[dict(kind="seq", pattern=f"{rel_}/%04d.png", n=len(fr), t0=round(f0 / fps, 3), t1=round(f1 / fps, 3))]),
          open(f"{od}/spec.json", "w"))
json.dump(boxes, open(f"{od}/boxes.json", "w"))
print("card_seq", od, len(fr), "frames", boxes[0], boxes[len(boxes) // 2], boxes[-1])
