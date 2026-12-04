#!/usr/bin/env python3
"""Read burned-in captions that are white text with a black outline and no box, with their times.

ocr_captions.py finds captions inside boxes. Many Uproot ads (video 45, video 64) use outlined white
captions instead. This keeps the white pixels that touch dark outline pixels in a horizontal band,
groups frames with the same text shape into one caption, and OCRs the middle frame of each group with
tesseract. The times give the original's sentence starts for anchors (1:1 ads).

Usage: ocr_outlined.py SRC.mp4 --band 760-880 --out captions.txt [--min 150] [--same 9]
  --band  rows (source px) where the captions sit
Output lines: "  3.42-   4.92  This is what's hiding behind the drum"
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg_exe, probe  # noqa: E402


def main():
    import cv2
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--band", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min", type=int, default=150, help="min outline-touching white pixels for a caption")
    ap.add_argument("--same", type=float, default=9, help="max mean difference of two frames' text shapes")
    a = ap.parse_args()
    y0, y1 = (int(v) for v in a.band.split("-"))
    info = probe(a.src)
    W, fps = info["width"], info["fps"]
    h = y1 - y0
    p = subprocess.Popen([ffmpeg_exe(), "-nostdin", "-v", "error", "-i", a.src, "-vf", f"crop={W}:{h}:0:{y0}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * h * 3
    rows, f = [], 0
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        im = np.frombuffer(b, np.uint8).reshape(h, W, 3).astype(np.int16)
        mn, mx = im.min(2), im.max(2)
        white = ((mn >= 225) & (mx - mn < 35)).astype(np.uint8)
        dark = cv2.dilate((mx < 60).astype(np.uint8), np.ones((5, 5), np.uint8))
        txt = white & dark
        thin = txt & (1 - cv2.morphologyEx(txt, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)))  # letters, not white areas
        cnt = int(thin.sum())
        if cnt > a.min:
            sig = cv2.resize(cv2.dilate(thin, np.ones((3, 3), np.uint8)) * 255, (48, 6), interpolation=cv2.INTER_AREA)
            ocr = (255 - cv2.dilate(txt, np.ones((2, 2), np.uint8)) * 255).astype(np.uint8)
            rows.append((f, sig, ocr))
        else:
            rows.append((f, None, None))
        f += 1
    segs, cur = [], None
    for r in rows:
        if r[1] is None:
            if cur:
                segs.append(cur)
            cur = None
            continue
        if cur and np.abs(cur[-1][1].astype(float) - r[1]).mean() < a.same:
            cur.append(r)
        else:
            if cur:
                segs.append(cur)
            cur = [r]
    if cur:
        segs.append(cur)
    lines, prev = [], None
    tmp = os.path.join(tempfile.mkdtemp(), "cap.png")
    for s in segs:
        if len(s) < 2:
            continue
        mid = s[len(s) // 2]
        cv2.imwrite(tmp, cv2.resize(mid[2], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
        t = subprocess.run(["tesseract", tmp, "-", "--psm", "7"], capture_output=True, text=True).stdout.strip()
        if t != prev:
            lines.append(f"{s[0][0] / fps:7.2f}-{(s[-1][0] + 1) / fps:7.2f}  {t}")
        prev = t
    open(a.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(len(lines), "captions ->", a.out)


if __name__ == "__main__":
    main()
