"""Caption masks for video70 from the 5 fps band samples (ocr/band, 2x scale): per sample the white box's column
extent (white top and bottom margin rows), carried to every 30 fps frame. Gaps up to 1.2 s between detections
get the union of both neighbours (captions run back to back). Box rows are fixed (864-899)."""
import cv2, numpy as np, glob, json, os
FPS, NF = 30.0, 9976
samples = {}
for p in sorted(glob.glob('ocr/band/b_*.png')):
    i = int(os.path.basename(p)[2:7]) - 1
    im = cv2.imread(p)
    w = im.min(2) > 225
    edge = w[14:19].all(0) & w[76:80].all(0)
    cols = np.nonzero(edge)[0]
    if len(cols) < 60:
        samples[i] = None; continue
    segs = np.split(cols, np.where(np.diff(cols) > 40)[0] + 1)
    seg = max(segs, key=len)
    samples[i] = None if len(seg) < 60 else (int(seg[0] // 2), int(seg[-1] // 2 + 1))
N = max(samples) + 1
box = [samples.get(i) for i in range(N)]
# fill short gaps with the union of the neighbours
filled = list(box)
i = 0
while i < N:
    if box[i] is None:
        j = i
        while j < N and box[j] is None: j += 1
        if 0 < i and j < N and (j - i) <= 6:
            a, b = box[i - 1], box[j]
            for k in range(i, j): filled[k] = (min(a[0], b[0]), max(a[1], b[1]))
        i = j
    else:
        i += 1
masks = {}
for f in range(NF):
    t = f / FPS
    s = t * 5
    lo, hi = int(np.floor(s)), int(np.ceil(s))
    cand = [filled[k] for k in range(max(0, lo - 1), min(N, hi + 2)) if filled[k]]   # +-1 sample margin in time
    if not cand: continue
    x0 = min(c[0] for c in cand) - 10; x1 = max(c[1] for c in cand) + 10
    masks[f] = [[max(0, x0), 854, min(720, x1), 909]]
json.dump(masks, open('masks_cap.json', 'w'))
print('samples', N, 'detected', sum(b is not None for b in box), 'filled', sum(b is not None for b in filled), 'masked frames', len(masks))
