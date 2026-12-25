"""statlabel.py KEY NAME T0 T1 CX CY W H ANG SIZE TEXT [--frame WxH] [--radius R] [--font F]: a static white label (rotated) as a
full-frame PNG item in rl/ov/KEY/spec.json. ANG in degrees counter-clockwise; SIZE = font px; TEXT lines split by |."""
import sys, json, os, argparse
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser()
for a in ("key", "name"): ap.add_argument(a)
for a in ("t0", "t1", "cx", "cy", "w", "h", "ang", "size"): ap.add_argument(a, type=float)
ap.add_argument("text"); ap.add_argument("--frame", default="1080x1908"); ap.add_argument("--radius", type=float, default=0.12)
ap.add_argument("--font", default="/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf")
ap.add_argument("--fill", default="255,255,255"); ap.add_argument("--ink", default="0,0,0"); ap.add_argument("--lh", type=float, default=1.18)
a = ap.parse_args()
FW, FH = map(int, a.frame.split("x")); W = "/tmp/claude-0/s/088234394265/scratchpad/launch/rl"
fill = tuple(map(int, a.fill.split(","))) + (255,); ink = tuple(map(int, a.ink.split(","))) + (255,)
lab = Image.new("RGBA", (int(a.w), int(a.h)), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
d.rounded_rectangle((0, 0, a.w - 1, a.h - 1), a.radius * min(a.w, a.h), fill=fill)
lines = a.text.split("|"); size = a.size
while True:
    f = ImageFont.truetype(a.font, int(size))
    if max(f.getbbox(t)[2] - f.getbbox(t)[0] for t in lines) <= 0.88 * a.w: break
    size *= 0.97
asc = f.getbbox("H"); lh = (asc[3] - asc[1]) * a.lh * 1.25
y0 = a.h / 2 - lh * (len(lines) - 1) / 2
for i, t in enumerate(lines):
    l, tt, r, b = f.getbbox(t); cy = y0 + i * lh
    d.text((a.w / 2 - (l + r) / 2, cy - (asc[1] + asc[3]) / 2), t, font=f, fill=ink)
rot = lab.rotate(a.ang, resample=Image.BICUBIC, expand=True)
img = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); img.alpha_composite(rot, (int(round(a.cx - rot.size[0] / 2)), int(round(a.cy - rot.size[1] / 2))))
os.makedirs(f"{W}/ov/{a.key}", exist_ok=True); fn = f"ov/{a.key}/{a.name}.png"; img.save(f"{W}/{fn}")
sp = f"{W}/ov/{a.key}/spec.json"; spec = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
spec["items"] = [it for it in spec["items"] if it.get("name") != a.name]
spec["items"].append(dict(kind="png", name=a.name, file=fn, t0=a.t0, t1=a.t1)); json.dump(spec, open(sp, "w"), indent=1)
print(a.name, "size", round(size, 1))
