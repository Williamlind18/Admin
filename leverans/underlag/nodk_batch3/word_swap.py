"""Per-frame swap of ONE text line on a moving/animated white card (black text on white). For each frame:
card = largest white component (min RGB > 228) touching ROWS, holes filled; text = dark pixels inside it;
text rows are grouped into bands, band LINE (0-based) is whited out and NEW is drawn with the same cap
height, centred on the old ink. Writes OUT/%04d.png + OUT/spec.json (overlay_bake format).

word_swap.py VIDEO F0 F1 LINE NEW OUT [--rows 300,515] [--margin 5] [--minw 120]
F0/F1 are frame numbers (F1 exclusive)."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
src, f0, f1, line, new, od = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
def opt(k, d):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
r0, r1 = map(int, opt("--rows", "300,515").split(",")); margin = int(opt("--margin", "5")); minw = int(opt("--minw", "120"))
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height,r_frame_rate", "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; n_, d_ = o["r_frame_rate"].split("/"); fps = float(n_) / float(d_)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f0 / fps:.4f}", "-i", src, "-frames:v", str(f1 - f0),
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8)[: (f1 - f0) * W * H * 3].reshape(-1, H, W, 3)
_f = ImageFont.truetype(FONT, 200); _b = _f.getbbox("H"); capr = (_b[3] - _b[1]) / 200
os.makedirs(od, exist_ok=True); log = []
for i in range(len(fr)):
    f = fr[i]; white = f.min(axis=2) > 228
    lab, n = ndi.label(white)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    best = None
    if n:
        cnt = np.bincount(lab[r0:r1].ravel(), minlength=n + 1); cnt[0] = 0
        for c in np.argsort(cnt)[::-1][:3]:
            if cnt[c] == 0: break
            ys, xs = np.where(lab == c)
            if xs.max() - xs.min() >= minw: best = c; break
    if best is not None:
        card = ndi.binary_fill_holes(lab == best)
        text = card & (f.max(axis=2) < 140)
        rows = np.where(text.sum(1) > 0)[0]
        bands = []
        if len(rows):
            s = p = rows[0]
            for r in rows[1:]:
                if r > p + 3: bands.append((s, p)); s = r
                p = r
            bands.append((s, p))
        bands = [b for b in bands if b[1] - b[0] >= 6]
        if len(bands) > line:
            a, b = bands[line]
            cols = np.where(text[a:b + 1].sum(0) > 0)[0]
            x0, x1 = cols.min(), cols.max()
            d = ImageDraw.Draw(im)
            # white-out the old ink (only inside the card)
            box = np.zeros((H, W), bool); box[max(0, a - margin):b + margin + 1, max(0, x0 - margin):x1 + margin + 1] = True
            box &= card
            alpha = np.array(im)[..., 3]; arr = np.array(im)
            arr[box] = (255, 255, 255, 255); im = Image.fromarray(arr); d = ImageDraw.Draw(im)
            size = (b - a + 1) / capr
            fnt = ImageFont.truetype(FONT, max(1, int(round(size))))
            bb = fnt.getbbox(new); hb = fnt.getbbox("H")
            cx = (x0 + x1) / 2; cy = (a + b) / 2
            d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (hb[3] - hb[1]) / 2 - hb[1]), new, font=fnt, fill=(0, 0, 0, 255))
            log.append((f0 + i, int(a), int(b), int(x0), int(x1)))
        else:
            log.append((f0 + i, "bands", len(bands)))
    else:
        log.append((f0 + i, "nocard"))
    im.save(f"{od}/{i:04d}.png")
rel_ = os.path.relpath(od, os.path.dirname(os.path.dirname(od)))
json.dump(dict(items=[dict(kind="seq", pattern=f"{rel_}/%04d.png", n=len(fr), t0=round(f0 / fps, 3), t1=round(f1 / fps, 3))]),
          open(f"{od}/spec.json", "w"))
json.dump(log, open(f"{od}/log.json", "w"))
bad = [l for l in log if len(l) != 5]
print("word_swap", od, len(fr), "frames; not swapped:", bad[:10], len(bad))
