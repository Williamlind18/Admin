#!/usr/bin/env python3
"""mr7tvatt: the zoom from the scrolled screenshot into the comments (frames 3708-3721, 131.0-131.5 s).
ECC lost the screenshot there (anisotropic warps), so the s and c warps are replaced by a smooth isotropic zoom:
the scale is a monotone spline through the reliable frames on both sides (s 3699-3709, c 3720-3727),
and the translation a spline of the scale. c = s o W0 (W0: scale 0.712, t 106.5, 425.5). Writes mr7w/warps.json."""
import json, numpy as np
from scipy.interpolate import PchipInterpolator as P
W0a, W0x, W0y = 0.712, 106.5, 425.5
w = json.load(open("mr7w/warps.json"))
def s_of(f):
    if f < 3710:
        m = np.array(w["s"][str(f)][0]); return m[0, 0], m[0, 2], m[1, 2]
    m = np.array(w["c"][str(f)][0]); a = m[0, 0] / W0a; return a, m[0, 2] - a * W0x, m[1, 2] - a * W0y
kf = list(range(3699, 3710)) + list(range(3720, 3728))
pa = P(kf, [s_of(f)[0] for f in kf])
ka, ktx = zip(*sorted((s_of(f)[0], s_of(f)[1]) for f in kf)); ptx = P(ka, ktx)
kt = list(range(3699, 3708)) + list(range(3720, 3728))   # ty is unreliable from 3708 on
ta, tty = zip(*sorted((s_of(f)[0], s_of(f)[2]) for f in kt)); pty = P(ta, tty)
for f in range(3708, 3722):
    a = float(pa(f)); tx = float(ptx(a)); ty = float(pty(a))
    w["s"][str(f)] = [[[a, 0.0, tx], [0.0, a, ty]], 0.95]
    w["c"][str(f)] = [[[a * W0a, 0.0, a * W0x + tx], [0.0, a * W0a, a * W0y + ty]], 0.9]
    print(f, round(a, 4), round(tx, 2), round(ty, 2))
json.dump(w, open("mr7w/warps.json", "w"))
# ---- refine 3708-3719 (the screenshot is still on screen): scale + translation by template matching of the
# bar/comments band of the Swedish screenshot against the caption-free Swedish frame
import subprocess, cv2
H, W = 1280, 720
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "clean/mr7tvatt_clean.mp4", "-vf", "select=between(n\\,3708\\,3719)", "-vsync", "0",
                      "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
G = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
S = cv2.cvtColor(cv2.imread("mr7w/sv_129.8.png"), cv2.COLOR_BGR2GRAY).astype(np.float32)
bx0, by0, bx1, by1 = 110, 585, 615, 760
ref = {}
for i, f in enumerate(range(3708, 3720)):
    m = np.array(w["s"][str(f)][0]); a0, tx0, ty0 = m[0, 0], m[0, 2], m[1, 2]
    best = (-2, None)
    for a in a0 * (1 + np.arange(-0.02, 0.0201, 0.0025)):
        t = cv2.resize(S[by0:by1, bx0:bx1], None, fx=a, fy=a, interpolation=cv2.INTER_AREA)
        px, py = a * bx0 + tx0, a * by0 + ty0          # predicted top-left in the frame
        X0, Y0 = int(px) - 24, int(py) - 24
        X0c, Y0c = max(0, X0), max(0, Y0)
        reg = G[i][Y0c:min(H, Y0 + t.shape[0] + 48), X0c:min(W, X0 + t.shape[1] + 48)]
        if reg.shape[0] < t.shape[0] or reg.shape[1] < t.shape[1]:
            tw = min(t.shape[1], reg.shape[1]); t = t[:, :tw]
            if reg.shape[0] < t.shape[0]: continue
        r = cv2.matchTemplate(reg, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]: best = (mv, (a, X0c + ml[0] - a * bx0, Y0c + ml[1] - a * by0))
    ref[f] = best
    print("refine", f, round(best[0], 3), [round(v, 2) for v in best[1]], "model", round(a0, 4), round(tx0, 2), round(ty0, 2))
# smooth the refined path (3 point) and write
fs = sorted(ref); A = np.array([ref[f][1] for f in fs])
As = A.copy()
for k in range(1, len(fs) - 1): As[k] = 0.25 * A[k - 1] + 0.5 * A[k] + 0.25 * A[k + 1]
for f, (a, tx, ty) in zip(fs, As):
    w["s"][str(f)] = [[[a, 0.0, tx], [0.0, a, ty]], 0.95]
    w["c"][str(f)] = [[[a * W0a, 0.0, a * W0x + tx], [0.0, a * W0a, a * W0y + ty]], 0.9]
json.dump(w, open("mr7w/warps.json", "w")); print("written refined")
