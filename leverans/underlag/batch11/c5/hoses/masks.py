#!/usr/bin/env python3
"""masks.py SRC OUTJSON START END -> per-frame rects over the white label pills (top) and captions (middle)."""
import numpy as np, subprocess, json, sys
from scipy import ndimage
src, out, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
W, H = 720, 900
r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a:.3f}', '-i', src, '-t', f'{b - a:.3f}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)
masks = {}
for i, f in enumerate(fr):
    rects = []
    mn = f.min(axis=2)
    for (y0, y1, thr, minarea, pad) in ((20, 110, 232, 150, 5), (590, 720, 190, 25, 9)):
        m = mn[y0:y1] > thr
        if y0 == 590:  # caption text: light pixels next to the dark outline
            mx = f[y0:y1].max(axis=2)
            dark = ndimage.binary_dilation(mx < 70, iterations=3)
            m = (mn[y0:y1] > 190) & dark
        lab, n = ndimage.label(m)
        boxes = []
        for k, sl in enumerate(ndimage.find_objects(lab), 1):
            area = (lab[sl] == k).sum()
            if area < minarea: continue
            boxes.append((sl[1].start, sl[0].start + y0, sl[1].stop, sl[0].stop + y0))
        if y0 == 590 and boxes:  # captions: one rect around all text pieces
            x0 = min(q[0] for q in boxes); x1 = max(q[2] for q in boxes); yy0 = min(q[1] for q in boxes); yy1 = max(q[3] for q in boxes)
            boxes = [(x0, yy0, x1, yy1)]
        for (x0, yy0, x1, yy1) in boxes:
            rects.append([max(0, x0 - pad), max(0, yy0 - pad), min(W, x1 + pad), min(H, yy1 + pad)])
    masks[i] = rects
json.dump(masks, open(out, 'w'))
n = sum(1 for v in masks.values() if v)
print(len(fr), 'frames,', n, 'with text; examples', masks[0], masks[len(masks) // 2], masks[len(masks) - 1])
