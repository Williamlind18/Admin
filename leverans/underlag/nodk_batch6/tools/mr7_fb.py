#!/usr/bin/env python3
"""mr7tvatt 112.3-141.95 s: replace the Swedish Facebook post/comment cards with NO/DA cards.
Each card template (Swedish median image) is tracked in the Swedish frames with ECC (affine), and the NO/DA text patch
(mr7_cards.py, rendered at 3x) is warped with the same transform onto the caption-free frames.
usage: mr7_fb.py LANG OUT.mp4    (writes frames F0..F1 of clean/mr7tvatt_clean.mp4 with the cards replaced)"""
import sys, json, subprocess, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mr7_cards as M
from PIL import Image
LANG, OUT = sys.argv[1], sys.argv[2]
W, H = 720, 1280; FPS = 1500 / 53
F0, F1 = 3170, 4022
if os.environ.get("MR7_RANGE"): F0, F1 = map(int, os.environ["MR7_RANGE"].split(","))
def rd(p, a, n, gray=False):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"select=between(n\\,{a}\\,{a+n-1})","-vsync","0",
                           "-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) if gray else f
    pr.stdout.close(); pr.wait()
T = {k: cv2.imread(f"mr7w/med_{k}.png") for k in ("p1", "p2", "c")}
# templates: (image, mask rect, frame range, init frame)
TPL = {
 "p1":  ("p1", (83, 240, 632, 1000), (3176, 3302), 3226),
 "p2":  ("p2", (87, 261, 632, 476), (3302, 3730), 3340),
 "p2b": ("p2", (87, 893, 632, 1030), (3302, 3730), 3340),
 "c":   ("c", (0, 325, 720, 934), (3640, 4020), 3750),
}
cache = "mr7w/warps.json"
if os.path.exists(cache):
    WARP = {k: {int(f): (np.array(v[0], np.float32), v[1]) for f, v in d.items()} for k, d in json.load(open(cache)).items()}
else:
    G = {F0 + i: g for i, g in enumerate(rd("sv/mr7tvatt.mp4", F0, F1 - F0, True))}
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5)
    WARP = {}
    for name, (tk, (x0, y0, x1, y1), (a, b), init) in TPL.items():
        tg = cv2.cvtColor(T[tk], cv2.COLOR_BGR2GRAY)
        mask = np.zeros((H, W), np.uint8); mask[y0:y1, x0:x1] = 255
        mask[921:1050] = 0 if name != "p2b" else mask[921:1050]
        tgs, masks = cv2.resize(tg, (W // 2, H // 2)), cv2.resize(mask, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
        res = {}
        for direction in (1, -1):
            w = np.eye(2, 3, dtype=np.float32); fails = 0
            f = init
            while a <= f <= b and f in G:
                try:
                    ws = w.copy(); ws[:, 2] /= 2
                    cc, ws = cv2.findTransformECC(tgs, cv2.resize(G[f], (W // 2, H // 2)), ws, cv2.MOTION_AFFINE, crit, masks, 5)
                    w2 = ws.copy(); w2[:, 2] *= 2
                    cc, w2 = cv2.findTransformECC(tg, G[f], w2, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 20, 1e-5), mask, 5)
                    ok = cc > 0.7
                except cv2.error:
                    cc, ok = 0.0, False
                if ok: w = w2; fails = 0; res[f] = (w.copy(), float(cc))
                else:
                    fails += 1; res[f] = (w.copy(), float(cc))
                    if fails > 6: break
                f += direction
        WARP[name] = res
        good = sum(1 for v in res.values() if v[1] > 0.7)
        print(name, "frames", len(res), "good", good, flush=True)
    json.dump({k: {str(f): [v[0].tolist(), v[1]] for f, v in d.items()} for k, d in WARP.items()}, open(cache, "w"))
    del G
# ---- patches (3x)
P1 = np.array(M.post1(LANG, T["p1"]))
PS = np.array(M.post_scroll(LANG, cv2.imread("mr7w/sv_129.8.png")))
P2 = np.array(M.post2(LANG, T["p2"])); P2t, P2b = P2.copy(), P2.copy(); P2t[880 * 3:] = 0; P2b[:880 * 3] = 0
SPANS = {1: (196, 414, 504, 439, "y"), 4: (506, 414, 618, 438, "o"), 2: (96, 598, 300, 624, "y"), 5: (96, 624, 184, 648, "o"),
         3: (96, 770, 364, 796, "y"), 6: (442, 796, 574, 820, "o")}
def hl_frac(fr_t):
    hsv = cv2.cvtColor(fr_t, cv2.COLOR_BGR2HSV)
    yel = (hsv[..., 0] >= 25) & (hsv[..., 0] <= 45) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150)
    ora = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 22) & (hsv[..., 1] > 150) & (hsv[..., 2] > 150)
    out = {}
    for k, (x0, y0, x1, y1, c) in SPANS.items():
        m = (yel if c == "y" else ora)[y0:y1, x0:x1]
        cols = np.where(m.sum(0) >= 4)[0]
        out[k] = 0.0 if len(cols) < 3 else min(1.0, (cols.max() + 1) / (x1 - x0))
    return out
def comp(fr, patch, w, rows=None):
    Mh = w.copy(); Mh[:, :2] /= patch.shape[1] / W
    wp = cv2.warpAffine(patch, Mh, (W, H), flags=cv2.INTER_AREA if abs(Mh[0, 0]) < 0.5 else cv2.INTER_LINEAR)
    a = wp[:, :, 3:4].astype(np.float32) / 255
    if rows is not None: a = a * rows[:, None, None]
    return (fr * (1 - a) + wp[:, :, 2::-1] * a).astype(np.uint8)
SVS = cv2.cvtColor(cv2.imread("mr7w/sv_129.8.png"), cv2.COLOR_BGR2GRAY).astype(np.float32)
def row_vis(cl, w):
    """zoom into the comments (3708-3721): per frame row, how much of the Swedish screenshot is still shown
    (the post text is cropped away first, then the whole screenshot cuts to the comments image)"""
    ws = cv2.warpAffine(SVS, w, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    g = cv2.cvtColor(cl, cv2.COLOR_BGR2GRAY).astype(np.float32)
    x0, x1 = int(max(0, w[0, 0] * 110 + w[0, 2])), int(min(W, w[0, 0] * 615 + w[0, 2]))
    ms, mc = np.median(ws[:, x0:x1], 1), np.median(g[:, x0:x1], 1)
    v = np.where(ms > 80, np.clip((mc - 30) / np.maximum(ms - 30, 1), 0, 1), (np.abs(mc - ms) < 25).astype(np.float32))
    v = cv2.blur(cv2.erode(v.astype(np.float32)[:, None], np.ones((7, 1))), (1, 7))[:, 0]
    return v.astype(np.float32)
enc = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","1500/53","-i","-",
                        "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv420p",OUT], stdin=subprocess.PIPE)
hmax = {k: 0.0 for k in SPANS}; ccache = {}
for i, (sv, cl) in enumerate(zip(rd("sv/mr7tvatt.mp4", F0, F1 - F0), rd("clean/mr7tvatt_clean.mp4", F0, F1 - F0))):
    f = F0 + i; fr = cl.copy()
    sv_ok = f in WARP.get("s", {}) and WARP["s"][f][1] > 0.65
    for name, patch in (("p1", P1), ("p2", P2t), ("p2b", P2b), ("s", PS), ("c", None)):
        if sv_ok and name in ("p2", "p2b"): continue
        v = WARP.get(name, {}).get(f)
        if v is None or v[1] <= 0.65: continue
        w = v[0]
        if name == "c":
            if f <= 3934:   # static comments: measure the Swedish highlight sweep
                back = cv2.warpAffine(sv, w, (W, H), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR)
                for k, x in hl_frac(back).items(): hmax[k] = max(hmax[k], x)
            key = tuple(round(hmax[k] * 20) for k in sorted(SPANS))
            if key not in ccache: ccache[key] = np.array(M.comments(LANG, T["c"], {k: q / 20 for k, q in zip(sorted(SPANS), key)}))
            patch = ccache[key]
            if abs(w[0, 0]) > 3.2:      # deep zoom: a 6x patch with the final highlights
                if "hi" not in ccache:
                    M.S = 6; ccache["hi"] = np.array(M.comments(LANG, T["c"], {k: 1.0 for k in SPANS})); M.S = 3
                patch = ccache["hi"]
        fr = comp(fr, patch, w, row_vis(cl, w) if name == "s" and 3708 <= f <= 3721 else None)
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print("written", OUT, "frames", i + 1, "hl", hmax)
