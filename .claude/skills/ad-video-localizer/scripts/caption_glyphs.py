#!/usr/bin/env python3
"""Find burned-in captions (black text on a white box) by their glyphs and write LaMa masks.

`burned_captions.py detect` looks for the box shape and found only about half of the frames on
video76: two-line boxes near the bottom edge, often on bright footage. This detector looks for the
text itself: black pixels next to white ones, closed into lines, with at least 35 % white around
them. On video76 it found every caption frame (0-59 s and 70-76 s) and nothing in between.

  caption_glyphs.py SRC.mp4 OUT.json --band 735-880 [--pad-x 24 --pad-y 18]

--band is the vertical range where the captions sit (measure one frame). OUT.json is
{frame: [[x0, y0, x1, y1]]}, one box per frame around all text lines, padded to cover the white box.
Each frame also gets its neighbours' box (text changes blend over a frame), then run
bridge_masks.py and lama_inpaint.py. Draw the boxes on a few frames before running LaMa.
"""
import argparse, json
import numpy as np
import cv2, imageio_ffmpeg

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--band", required=True, help="y0-y1 of the caption area in pixels")
ap.add_argument("--pad-x", type=int, default=24); ap.add_argument("--pad-y", type=int, default=18)
a = ap.parse_args()
Y0, Y1 = (int(v) for v in a.band.split("-"))

rd = imageio_ffmpeg.read_frames(a.src, pix_fmt="rgb24"); meta = next(rd); W, H = meta["size"]
k7 = np.ones((7, 7), np.uint8)
found = {}
n = 0
for f, b in enumerate(rd):
    n = f + 1
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3)[Y0:Y1].astype(np.int16)
    g = img.mean(2); sat = img.max(2) - img.min(2)
    white = ((g > 222) & (sat < 30)).astype(np.uint8)
    black = ((g < 70) & (sat < 40)).astype(np.uint8)
    glyph = black & cv2.dilate(white, k7)
    lines = cv2.morphologyEx(glyph, cv2.MORPH_CLOSE, np.ones((9, 25), np.uint8))
    cnt, _, st, _ = cv2.connectedComponentsWithStats(lines, 8)
    boxes = []
    for i in range(1, cnt):
        x, y, w, h, area = st[i]
        if area < 150 or h < 14 or h > 110 or w < 40:
            continue
        wx0, wy0, wx1, wy1 = max(0, x - 10), max(0, y - 6), min(W, x + w + 10), min(Y1 - Y0, y + h + 6)
        if white[wy0:wy1, wx0:wx1].mean() < 0.35 or glyph[y:y + h, x:x + w].sum() / float(w * h) < 0.04:
            continue
        boxes.append((int(x), int(y) + Y0, int(x + w), int(y + h) + Y0))
    if boxes:
        found[f] = (min(r[0] for r in boxes), min(r[1] for r in boxes), max(r[2] for r in boxes), max(r[3] for r in boxes))

out = {}
for f in range(n):
    near = [found[g] for g in (f - 1, f, f + 1) if g in found]
    if f in found or (f - 1 in found and f + 1 in found):
        x0 = min(r[0] for r in near); y0 = min(r[1] for r in near)
        x1 = max(r[2] for r in near); y1 = max(r[3] for r in near)
        out[str(f)] = [[max(0, x0 - a.pad_x), max(0, y0 - a.pad_y), min(W, x1 + a.pad_x), min(H, y1 + a.pad_y)]]
json.dump(out, open(a.out, "w"))
runs, start = [], None
for f in range(n + 1):
    if str(f) in out and start is None:
        start = f
    elif str(f) not in out and start is not None:
        runs.append(f"{start / meta['fps']:.2f}-{f / meta['fps']:.2f}"); start = None
print(f"{n} frames, {len(out)} with a caption: " + ", ".join(runs))
