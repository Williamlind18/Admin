#!/usr/bin/env python3
"""Fix the comment-card warps: in the scrolled screenshot c = s o W0 (W0 refined on frame 3674); drop sheared warps,
interpolate only between valid frames, no hold past the last valid frame."""
import json, numpy as np, cv2
W, H = 720, 1280
WARP = {k: {int(f): [np.array(v[0], np.float32), v[1]] for f, v in d.items()} for k, d in json.load(open("mr7w/warps_bak.json")).items()}
cur = {k: {int(f): [np.array(v[0], np.float32), v[1]] for f, v in d.items()} for k, d in json.load(open("mr7w/warps.json")).items()}
WARP["s"] = cur["s"]
# refine W0: med_c -> frame 3674 (template of 's'), similarity, brute force on the comment area
tc = cv2.cvtColor(cv2.imread("mr7w/med_c.png"), cv2.COLOR_BGR2GRAY).astype(np.float32)
ts = cv2.imread("mr7w/sv_129.8.png", cv2.IMREAD_GRAYSCALE).astype(np.float32)
roi = (slice(700, 1060), slice(110, 600))   # comments in the scrolled frame (above the caption)
best = None
for s in np.arange(0.700, 0.729, 0.002):
    for tx in np.arange(100, 112, 0.5):
        for ty in np.arange(418, 430, 0.5):
            M = np.float32([[s, 0, tx], [0, s, ty]])
            wp = cv2.warpAffine(tc, M, (W, H))[roi]; a = ts[roi]
            m = wp > 0
            c = np.corrcoef(wp[m], a[m])[0, 1]
            if best is None or c > best[0]: best = (c, s, tx, ty)
print("W0", best)
c0, s0, tx0, ty0 = best
W0 = np.vstack([np.float32([[s0, 0, tx0], [0, s0, ty0]]), [0, 0, 1]])
def ok(w):
    a = abs(w[0, 0]); return abs(w[0, 1]) < 0.05 * a and abs(w[1, 0]) < 0.05 * a and abs(w[0, 0] - w[1, 1]) < 0.08 * a
C = {f: v for f, v in WARP["c"].items() if v[1] > 0.65 and ok(v[0])}
for f, v in WARP["s"].items():
    if v[1] > 0.65 and f <= 3713:
        C[f] = [(np.vstack([v[0], [0, 0, 1]]) @ W0)[:2].astype(np.float32), 0.7]
cv = sorted(C)
for a_, b_ in zip(cv, cv[1:]):
    if 1 < b_ - a_ <= 30:
        for f in range(a_ + 1, b_):
            t = (f - a_) / (b_ - a_); C[f] = [(1 - t) * C[a_][0] + t * C[b_][0], 0.66]
WARP["c"] = C
for k in ("p2", "p2b", "p1"):
    WARP[k] = {f: v for f, v in cur[k].items()}
json.dump({k: {str(f): [np.asarray(v[0]).tolist(), v[1]] for f, v in d.items()} for k, d in WARP.items()}, open("mr7w/warps.json", "w"))
fps = 1500 / 53
print("c valid", len(C), "range", round(min(C) / fps, 2), round(max(C) / fps, 2))
