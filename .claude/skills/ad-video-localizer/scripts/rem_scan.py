#!/usr/bin/env python3
"""Find caption remnants left after caption removal: columns in the caption band that are still a white box
with black text (the boxed caption style, e.g. Uproot's). Prints runs of frames with the x range, so you can
add masks for them and run `lama_inpaint.py` again on just those frames.

Two cases it catches (video 73): captions OCR missed because the box sat on a white background (a Facebook
card, a white web page), and the frames at a caption change where the new, wider caption shows a frame or a few
before the OCR mask widens. A run whose x range spans the whole width is usually a white flash or a screen
recording, not a caption: look at it before masking.

Usage: rem_scan.py CLEAN.mp4 [--y0 962 --y1 1010] [--min-cols 6]
"""
import argparse, subprocess, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg_exe, probe  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("--y0", type=int, default=962, help="top of the caption text band (px)")
ap.add_argument("--y1", type=int, default=1010, help="bottom of the caption text band (px)")
ap.add_argument("--min-cols", type=int, default=6)
a = ap.parse_args()
info = probe(a.src); W = info["width"]; fps = float(info["fps"])
p = subprocess.Popen([ffmpeg_exe(), "-v", "error", "-i", a.src, "-vf", f"crop={W}:{a.y1-a.y0}:0:{a.y0}",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n = W * (a.y1 - a.y0) * 3
f = 0; hits = []
while True:
    b = p.stdout.read(n)
    if len(b) < n:
        break
    arr = np.frombuffer(b, np.uint8).reshape(a.y1 - a.y0, W, 3)
    mn = arr.min(axis=2); mx = arr.max(axis=2)
    white = (mn > 238).mean(axis=0); black = (mx < 70).mean(axis=0)
    cols = (white > 0.45) & ((white + black) > 0.93) & (black > 0.04)
    k = int(cols.sum())
    if k >= a.min_cols:
        xs = np.where(cols)[0]
        hits.append((f, k, int(xs.min()), int(xs.max())))
    f += 1
runs = []
for h in hits:
    if runs and h[0] - runs[-1][-1][0] <= 3:
        runs[-1].append(h)
    else:
        runs.append([h])
for r in runs:
    print(f"{r[0][0]/fps:7.2f}-{r[-1][0]/fps:7.2f} s  frames {r[0][0]}-{r[-1][0]}  n={len(r):3d}  "
          f"maxcols={max(h[1] for h in r):3d}  x={min(h[2] for h in r)}-{max(h[3] for h in r)}")
print(f"{f} frames scanned, {len(runs)} runs", file=sys.stderr)
