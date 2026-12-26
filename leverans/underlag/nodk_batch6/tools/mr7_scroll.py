#!/usr/bin/env python3
"""mr7tvatt 129-131.8 s: the scrolled post+comments screenshot. Tracks template 's' (sv frame 3674 = 129.8 s) and the
comments template 'c' (med_c, init scale 0.713) there, interpolates short gaps of 'c', saves mr7w/warps.json.
usage: mr7_scroll.py"""
import json, subprocess, numpy as np, cv2
W, H = 720, 1280; FS = 3674
WARP = {k: {int(f): [np.array(v[0], np.float32), v[1]] for f, v in d.items()} for k, d in json.load(open("mr7w/warps.json")).items()}
def rd(p, a, n):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"select=between(n\\,{a}\\,{a+n-1})","-vsync","0","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b = pr.stdout.read(W*H)
        if len(b) < W*H: return
        yield np.frombuffer(b, np.uint8).reshape(H, W)
A, B = 3640, 3740
G = {A + i: g for i, g in enumerate(rd("sv/mr7tvatt.mp4", A, B - A))}
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
def track(tg, mask, init_f, w0, lo, hi):
    res = {}
    for d in (1, -1):
        w = w0.copy(); f = init_f; fails = 0
        while lo <= f <= hi and f in G:
            inv = cv2.invertAffineTransform(w)
            inside = cv2.warpAffine(np.full((H, W), 255, np.uint8), inv, (W, H), flags=cv2.INTER_NEAREST)
            m = cv2.bitwise_and(mask, inside)
            try: cc, w2 = cv2.findTransformECC(tg, G[f], w.copy(), cv2.MOTION_AFFINE, crit, m, 5)
            except cv2.error: cc = 0
            if cc > 0.65: w = w2; res[f] = [w.copy(), float(cc)]; fails = 0
            else:
                fails += 1
                if fails > 3: break
            f += d
    return res
ts = cv2.imread("mr7w/sv_129.8.png", cv2.IMREAD_GRAYSCALE)
ms = np.zeros((H, W), np.uint8); ms[228:398, 100:625] = 255; ms[588:690, 100:625] = 255
S = track(ts, ms, FS, np.eye(2, 3, dtype=np.float32), A, 3730)
WARP["s"] = S; print("s", len(S), min(S), max(S))
tc = cv2.cvtColor(cv2.imread("mr7w/med_c.png"), cv2.COLOR_BGR2GRAY)
mc = np.zeros((H, W), np.uint8); mc[325:934, 0:720] = 255
C = track(tc, mc, FS, np.float32([[0.713, 0, 105.7], [0, 0.713, 425]]), A, 3735)
print("c-scroll", len(C), min(C) if C else None, max(C) if C else None)
for f, v in C.items():
    if f not in WARP["c"] or WARP["c"][f][1] <= 0.65: WARP["c"][f] = v
# interpolate short gaps of c (camera moves smoothly; crossfades defeat ECC)
cv = sorted(f for f, v in WARP["c"].items() if v[1] > 0.65)
for a_, b_ in zip(cv, cv[1:]):
    if 1 < b_ - a_ <= 30:
        wa, wb = WARP["c"][a_][0], WARP["c"][b_][0]
        for f in range(a_ + 1, b_):
            t = (f - a_) / (b_ - a_); WARP["c"][f] = [(1 - t) * wa + t * wb, 0.66]
last = max(cv)
for f in range(last + 1, 4018): WARP["c"][f] = [WARP["c"][last][0], 0.66]
json.dump({k: {str(f): [np.asarray(v[0]).tolist(), v[1]] for f, v in d.items()} for k, d in WARP.items()}, open("mr7w/warps.json", "w"))
print("saved")
