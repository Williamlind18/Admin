"""Second-pass caption masks for video65. Per OCR caption segment (ocr/segs.json, 5 fps) one box for the whole
segment: the widest reliable white-box detection inside it, else a width estimated from the caption text.
Frames within 6 frames of a segment boundary get the union of both captions' boxes. Output masks3.json and
fix.json (only frames whose new box is not already inside the first-pass mask, as the union of both)."""
import json, subprocess, numpy as np, cv2
from PIL import ImageFont
FPS = 2997 / 125; W, Y0, Y1 = 720, 740, 900; NB = 8643        # lama_full has frames 0..8642
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "src.mp4", "-vf", f"crop={W}:{Y1-Y0}:0:{Y0}", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n = W * (Y1 - Y0) * 3
det = []
while len(det) < NB:
    b = p.stdout.read(n)
    if len(b) < n: break
    a = np.frombuffer(b, np.uint8).reshape(Y1 - Y0, W, 3)
    white = (a.min(axis=2) > 215).astype(np.uint8) * 255
    closed = cv2.morphologyEx(white, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (13, 7)))
    k, lab, st, _ = cv2.connectedComponentsWithStats(closed)
    bx = None
    for i in range(1, k):
        x, y, w, h, area = [int(v) for v in st[i]]
        if 50 <= w <= 700 and 30 <= h <= 62 and area / (w * h) > 0.8 and abs(x + w / 2 - 360) < 60:
            dark = float((a[y:y + h, x:x + w].max(axis=2) < 110).mean())
            if 0.05 < dark < 0.45 and (bx is None or w > bx[2] - bx[0]):
                bx = [x, y + Y0, x + w, y + h + Y0]
    det.append(bx)
p.stdout.close(); p.terminate()
print("frames", len(det), "detected", sum(d is not None for d in det))
F = ImageFont.truetype("fonts/Montserrat-Bold.ttf", 28)
segs = json.load(open("ocr/segs.json"))
boxes = []                     # (f0, f1, box)
for s in segs:
    f0, f1 = int(round(s["start"] * FPS)), min(NB, int(round(s["end"] * FPS)))
    est = min(712, F.getlength(s["best"]) * 1.05 + 30)
    ds = [d for d in det[f0:f1] if d]
    good = [d for d in ds if (d[2] - d[0]) > 0.55 * est]
    if good:
        x0 = min(d[0] for d in good); x1 = max(d[2] for d in good)
        y0 = min(d[1] for d in good); y1 = max(d[3] for d in good)
        raw = [x0, y0, x1, y1]
        box = [x0 - 10, y0 - 8, x1 + 10, y1 + 8]
    else:
        raw = [360 - est / 2, 800, 360 + est / 2, 846]
        box = [360 - est / 2 - 18, 792, 360 + est / 2 + 18, 858]
    box = [int(max(0, box[0])), int(box[1]), int(min(W, box[2])), int(box[3])]
    boxes.append((f0, f1, box, bool(good), [int(v) for v in raw]))
masks, raws = {}, {}
U = lambda r, b: b if r is None else [min(r[0], b[0]), min(r[1], b[1]), max(r[2], b[2]), max(r[3], b[3])]
for f0, f1, box, _, raw in boxes:
    for f in range(max(0, f0 - 6), min(NB, f1 + 6)):
        masks[f] = U(masks.get(f), box)
        raws[f] = U(raws.get(f), raw)
old = {int(k): v[0] for k, v in json.load(open("masks.json")).items()}
fix = {}
for f, r in masks.items():
    o = old.get(f)
    q = raws[f]
    if o and q[0] >= o[0] and q[2] <= o[2] and q[1] >= o[1] and q[3] <= o[3]:
        continue
    u = r if not o else [min(r[0], o[0]), min(r[1], o[1]), max(r[2], o[2]), max(r[3], o[3])]
    fix[f] = [u]
json.dump({k: [v] for k, v in masks.items()}, open("masks3.json", "w"))
json.dump(fix, open("fix.json", "w"))
print("segments", len(boxes), "estimated (no detection)", sum(1 for b in boxes if not b[3]), "masked", len(masks), "to fix", len(fix))
