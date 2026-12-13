#!/usr/bin/env python3
"""Frame map: every frame of an edited Swedish ad -> best source frame (native frame index) over one or more sources.
Tiny grey thumbnails with the caption band masked; L2 nearest neighbour.
usage: fmap.py SV.mp4 OUT.json SRC1.mp4 [SRC2.mp4 ...] [--mask 0.62,0.88]"""
import json, subprocess, sys, os
import numpy as np
a = sys.argv[1:]
mask = (0.62, 0.88)
if '--mask' in a:
    i = a.index('--mask'); mask = tuple(float(x) for x in a[i + 1].split(',')); del a[i:i + 2]
SV, OUT, SRCS = a[0], a[1], a[2:]
TW, TH = 24, 42
def thumbs(p, cache=True):
    cp = f"{os.path.dirname(OUT)}/thumbs_{os.path.basename(p)}.npy"
    if cache and os.path.exists(cp): return np.load(cp)
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", f"scale={TW}:{TH}:flags=area,format=gray",
                        "-vsync", "0", "-f", "rawvideo", "-"], capture_output=True).stdout
    t = np.frombuffer(b, np.uint8).reshape(-1, TH, TW).astype(np.float32)
    if cache: np.save(cp, t)
    return t
e = thumbs(SV, cache=False).copy(); e_full = e.copy()
e[:, int(mask[0] * TH):int(mask[1] * TH)] = 0
srcs = [thumbs(p) for p in SRCS]
off = np.cumsum([0] + [len(s) for s in srcs])
s = np.concatenate(srcs).copy(); s[:, int(mask[0] * TH):int(mask[1] * TH)] = 0
E = e.reshape(len(e), -1); Sm = s.reshape(len(s), -1)
e2 = (E ** 2).sum(1)[:, None]; s2 = (Sm ** 2).sum(1)[None, :]
best, dist = [], []
# priority: the first source (in argument order) whose best match is within max(6, 1.5 x overall best) wins
for i0 in range(0, len(E), 400):
    d = np.sqrt(np.maximum(e2[i0:i0 + 400] + s2 - 2 * E[i0:i0 + 400] @ Sm.T, 0) / E.shape[1])
    gb = d.min(1)
    for r in range(len(d)):
        for q in range(len(srcs)):
            seg = d[r, off[q]:off[q + 1]]; j = int(seg.argmin())
            if seg[j] <= max(6.0, 1.5 * gb[r]) or q == len(srcs) - 1:
                if seg[j] > max(6.0, 1.5 * gb[r]):
                    j = int(d[r].argmin()); best.append(j); dist.append(float(d[r, j]))
                else:
                    best.append(off[q] + j); dist.append(float(seg[j]))
                break
best = np.array(best)
si = np.searchsorted(off, best, side='right') - 1
cut = np.r_[0, np.abs(np.diff(e_full, axis=0)).mean((1, 2))]
json.dump({"src_idx": si.tolist(), "frame": (best - off[si]).tolist(), "dist": [round(x, 2) for x in dist],
           "cut": [round(float(x), 2) for x in cut], "n": len(E), "srcs": SRCS, "n_src": [len(x) for x in srcs]}, open(OUT, "w"))
print(SV, "frames", len(E), "| dist median", np.median(dist).round(2), "| >28:", int((np.array(dist) > 28).sum()))
