#!/usr/bin/env python3
"""Find burned-in white label boxes (near-white filled rectangles with dark text) in a video, outside the caption band.
usage: label_scan.py VIDEO OUT.json [--fps 10] [--band y0,y1]  -> spans [{t0,t1,box:[x0,y0,x1,y1]}] (box = union over span)"""
import json, subprocess, sys
import numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
FPS = float(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 10
band = [float(v) for v in sys.argv[sys.argv.index("--band") + 1].split(",")] if "--band" in sys.argv else None
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                               "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]
w, h = W // 2, H // 2
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", f"fps={FPS},scale={w}:{h}", "-f", "rawvideo",
                      "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
dets = []
i = 0
while True:
    b = p.stdout.read(w * h * 3)
    if len(b) < w * h * 3:
        break
    im = np.frombuffer(b, np.uint8).reshape(h, w, 3)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 2] > 228) & (hsv[..., 1] < 28)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(white)
    for j in range(1, n):
        x, y, bw, bh, a = st[j]
        if bw < 0.15 * w or bh < 0.02 * h or bh > 0.2 * h or bw > 0.97 * w:
            continue
        if a / (bw * bh) < 0.8:
            continue
        if band and band[0] * h < y + bh / 2 < band[1] * h:
            continue
        roi = im[y:y + bh, x:x + bw]
        dark = (cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) < 90).mean()
        if not 0.03 < dark < 0.45:  # needs text ink, but not a dark photo
            continue
        dets.append((i / FPS, [int(2 * x), int(2 * y), int(2 * (x + bw)), int(2 * (y + bh))]))
    i += 1
spans = []
for t, bx in dets:
    for s in spans:
        if t - s["t1"] <= 2.5 / FPS and abs(s["box"][1] - bx[1]) < 0.04 * H and abs(s["box"][0] - bx[0]) < 0.1 * W:
            s["t1"] = t; s["box"] = [min(s["box"][0], bx[0]), min(s["box"][1], bx[1]), max(s["box"][2], bx[2]), max(s["box"][3], bx[3])]
            s["n"] += 1
            break
    else:
        spans.append(dict(t0=t, t1=t, box=bx, n=1))
spans = [s for s in spans if s["n"] >= 3]
json.dump(spans, open(out, "w"), indent=1)
for s in spans:
    print(f"{s['t0']:7.2f}-{s['t1']:7.2f}  box {s['box']}  n={s['n']}")
