#!/usr/bin/env python3
"""Fill gaps in mr7w/warps.json: for frames where a card template was not tracked, estimate the warp with SIFT + RANSAC
(similarity) and refine with ECC on the overlapping part. usage: mr7_fill.py"""
import json, subprocess, numpy as np, cv2
W, H = 720, 1280; F0, F1 = 3170, 4022
TPL = {"p2b": ("p2", (87, 893, 632, 1030), (3302, 3730)), "c": ("c", (0, 325, 720, 934), (3650, 4017)),
       "p2": ("p2", (87, 261, 632, 476), (3302, 3730)), "p1": ("p1", (83, 240, 632, 1000), (3176, 3302))}
WARP = {k: {int(f): [np.array(v[0], np.float32), v[1]] for f, v in d.items()} for k, d in json.load(open("mr7w/warps.json")).items()}
def rd(p, a, n):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"select=between(n\\,{a}\\,{a+n-1})","-vsync","0","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b = pr.stdout.read(W*H)
        if len(b) < W*H: return
        yield np.frombuffer(b, np.uint8).reshape(H, W)
G = {F0 + i: g for i, g in enumerate(rd("sv/mr7tvatt.mp4", F0, F1 - F0))}
sift = cv2.SIFT_create(4000)
bf = cv2.BFMatcher()
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5)
def ecc(tg, mask, img, w):
    # restrict the mask to template pixels that land inside the frame
    inv = cv2.invertAffineTransform(w)
    inside = cv2.warpAffine(np.full((H, W), 255, np.uint8), inv, (W, H), flags=cv2.INTER_NEAREST)
    m = cv2.bitwise_and(mask, inside)
    if m.sum() / 255 < 4000: return 0.0, w
    try:
        cc, w2 = cv2.findTransformECC(tg, img, w.copy(), cv2.MOTION_AFFINE, crit, m, 5)
        return cc, w2
    except cv2.error: return 0.0, w
for name, (tk, (x0, y0, x1, y1), (a, b)) in TPL.items():
    tg = cv2.cvtColor(cv2.imread(f"mr7w/med_{tk}.png"), cv2.COLOR_BGR2GRAY)
    mask = np.zeros((H, W), np.uint8); mask[y0:y1, x0:x1] = 255
    if name != "p2b": mask[921:1050] = 0
    kt, dt = sift.detectAndCompute(tg, mask)
    res = WARP.setdefault(name, {}); n_new = 0
    for f in range(a, b + 1):
        if f not in G or (f in res and res[f][1] > 0.7): continue
        cands = []
        for nb in (f - 1, f + 1, f - 2, f + 2):
            if nb in res and res[nb][1] > 0.7: cands.append(res[nb][0])
        kf, df = sift.detectAndCompute(G[f], None)
        if df is not None and len(kf) > 20:
            ms = bf.knnMatch(dt, df, k=2)
            good = [m for m, n in (p for p in ms if len(p) == 2) if m.distance < 0.75 * n.distance]
            if len(good) >= 12:
                src = np.float32([kt[m.queryIdx].pt for m in good]); dst = np.float32([kf[m.trainIdx].pt for m in good])
                A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4)
                if A is not None and inl.sum() >= 10: cands.append(A.astype(np.float32))
        best = (0.0, None)
        for w in cands:
            cc, w2 = ecc(tg, mask, G[f], w)
            if cc > best[0]: best = (cc, w2)
        if best[1] is not None and best[0] > 0.65:
            res[f] = [best[1], float(best[0])]; n_new += 1
    # p2b: fall back to the p2 warp during the hold
    if name == "p2b":
        for f in range(3302, 3640):
            if (f not in res or res[f][1] <= 0.7) and f in WARP["p2"] and WARP["p2"][f][1] > 0.7:
                res[f] = [WARP["p2"][f][0], 0.71]; n_new += 1
    print(name, "filled", n_new, "valid", sum(1 for f in range(a, b + 1) if f in res and res[f][1] > 0.65), "of", b - a + 1, flush=True)
json.dump({k: {str(f): [np.asarray(v[0]).tolist(), v[1]] for f, v in d.items()} for k, d in WARP.items()}, open("mr7w/warps.json", "w"))
