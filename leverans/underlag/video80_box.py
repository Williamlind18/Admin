#!/usr/bin/env python3
"""Put the Maskinrent box in place of the Uproot box in video80's end shot (frames 1606-1686).

- Our box: the front of the shop's podium photo (img4) rectified to a flat texture; the left side face is the
  front's left edge colours continued round the corner, shaded like the Uproot box's side. Kept at its real
  proportions (0.872 wide per high), so it is as wide as the Uproot box and about 15 % taller.
- Tracked with the homographies from track80.py (reference frame 1640 -> each frame).
- Graded to the scene: the Uproot box's white areas set the colour (213, 215, 205) and the light falloff.
- The old reflection on the counter is replaced by a LaMa clean plate (cleanplate80.py), and our box gets a
  new reflection: mirrored about its bottom edge, compressed like the original's (x0.63), blurred, fading.
- The loose tablet in front (bottom left) and the character's fingers over the right edge stay in front.
Usage: box80.py IN_END.mp4(frames from 1560) OUT.mp4 [--png 1606,1640,1686]
"""
import argparse, json, subprocess
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--png", default="")
ap.add_argument("--off", type=int, default=1560)
a = ap.parse_args()
PNG = {int(x) for x in a.png.split(",") if x}
W, H, F0, F1 = 720, 1280, 1606, 1686

tr = json.load(open("track80.json"))
HS = {int(k): np.array(v, np.float64) for k, v in tr["H"].items()}

# --- our box texture ------------------------------------------------------------------------------------------
img4 = cv2.imread("shop/img4.png")[..., ::-1].astype(np.float32)
Q4 = np.float32([[264, 150], [759, 148], [758, 725], [267, 707]])   # front face corners, 2 px inside the edges
TW, TH = 600, 688
front = cv2.warpPerspective(img4, cv2.getPerspectiveTransform(Q4, np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]])),
                            (TW, TH), flags=cv2.INTER_CUBIC)
SW = 60
side = np.repeat(front[:, 2:14].mean(1, keepdims=True), SW, 1)

# --- geometry in the reference frame (1640) ---------------------------------------------------------------------
FRONT_O = np.float32([[171, 457.2], [585, 459.7], [585, 920.0], [171, 944.4]])
SIDE_O = np.float32([[142, 455.5], [171, 457.2], [171, 944.4], [142, 936.0]])
TABLET_Z = np.float32([[80, 911], [246, 911], [247, 1018], [80, 1018]])     # loose tablet + its reflection stay
HAND_Z = np.float32([[538, 560], [600, 560], [600, 880], [538, 880]])       # fingers over the right edge
COUNTER_EDGE = 1203.0                                                        # front edge of the worktop

# --- grading: the Uproot box's white areas in frame 1640 ----------------------------------------------------------
GAIN = np.array([213.5 / 242.7, 215.2 / 243.0, 204.9 / 242.5], np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
SHADE = ((0.041 * xx + 0.026 * yy + 179.9) / 211.2)[..., None]


def side_factor(frame):
    """Uproot side strip brightness relative to the front's left teal area (both printed teal)."""
    s = frame[600:880, 146:166].reshape(-1, 3).mean(0)
    f = frame[700:880, 176:190].reshape(-1, 3).mean(0)
    return float(np.clip(s.mean() / max(1, f.mean()), 0.55, 0.95))


def warp_tex(tex, quad):
    th, tw = tex.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), quad.astype(np.float32))
    col = cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_AREA if tw > 400 else cv2.INTER_LINEAR)
    al = cv2.warpPerspective(np.ones((th, tw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
    return col, al


def poly_mask(poly, feather=1.2):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.round(poly * 8).astype(np.int32)], 1.0, cv2.LINE_AA, shift=3)
    return cv2.GaussianBlur(m, (0, 0), feather) if feather else m


tf = lambda pts, h: cv2.perspectiveTransform(pts[None].astype(np.float64), h)[0].astype(np.float32)

plate = cv2.imread("plate1640.png")[..., ::-1].astype(np.float32)
pmask = cv2.GaussianBlur(cv2.imread("platemask.png", 0).astype(np.float32) / 255, (0, 0), 3)

n = W * H * 3
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
rng = np.random.default_rng(80)
f = a.off
sf = None
while True:
    b = dec.stdout.read(n)
    if len(b) < n: break
    if f < F0:
        f += 1; continue
    if f > F1: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    if sf is None:
        sf = side_factor(fr)
        print("side factor", round(sf, 3))
    h = HS[f]
    # 1) clean counter (old reflection out)
    pl = cv2.warpPerspective(plate, h, (W, H), flags=cv2.INTER_LINEAR)
    pm = cv2.warpPerspective(pmask, h, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    base = fr * (1 - pm) + pl * pm
    # 2) our box layer (side, then front), graded
    fq, sq = tf(FRONT_O, h), tf(SIDE_O, h)
    sc, sa = warp_tex(side, sq)
    fc, fa = warp_tex(front, fq)
    col = (sc * (sa * (1 - fa))[..., None] * sf + fc * fa[..., None]) * GAIN * SHADE
    al = np.clip(sa * (1 - fa) + fa, 0, 1)
    col = cv2.GaussianBlur(col, (0, 0), 0.6); al = cv2.GaussianBlur(al, (0, 0), 0.6)
    colu = col / np.maximum(al[..., None], 1e-4)                      # un-premultiplied box colour
    # 3) new reflection: mirror about the front's bottom edge, compressed like the original's
    bl, br = fq[3], fq[2]
    slope = (br[1] - bl[1]) / (br[0] - bl[0])
    yb = bl[1] + (xx - bl[0]) * slope
    d = yy - yb
    src_y = yb - d / 0.63
    rc = cv2.remap(colu, xx, src_y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    ra = cv2.remap(al, xx, src_y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    edge = tf(np.float32([[360, COUNTER_EDGE]]), h)[0][1]
    strength = np.where(d > 0, 0.40 * np.exp(-d / 120.0), 0) * np.clip((edge - yy) / 18, 0, 1)
    ra = cv2.GaussianBlur(ra * strength, (0, 0), 3.5)
    rc = cv2.GaussianBlur(rc, (0, 0), 5.5)
    keep_t = poly_mask(tf(TABLET_Z, h))
    ra = ra * (1 - keep_t)
    base = base * (1 - ra[..., None]) + rc * ra[..., None]
    # 4) the box itself, with the tablet and the fingers kept in front
    g = fr[..., 1] - np.maximum(fr[..., 0], fr[..., 2])
    hand = np.clip((g - 12) / 14, 0, 1) * poly_mask(tf(HAND_Z, h), 2)
    # in the tablet zone keep only tablet / worktop pixels, not the old box's dark teal bottom band
    lum = fr.mean(2)
    oldbox = np.maximum(np.clip((115 - lum) / 25, 0, 1), np.clip((fr[..., 2] - fr[..., 0] - 35) / 15, 0, 1))
    keep_tb = keep_t * (1 - cv2.GaussianBlur(oldbox, (0, 0), 0.8))
    keep = np.maximum(keep_tb, cv2.GaussianBlur(hand, (0, 0), 0.8))
    aa = (al * (1 - keep))[..., None]
    noise = rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    out = base * (1 - aa) + (colu + noise) * aa
    out = np.clip(out, 0, 255).astype(np.uint8)
    if f in PNG:
        cv2.imwrite(f"box80_{f}.png", out[..., ::-1])
    enc.stdin.write(out.tobytes())
    f += 1
dec.stdout.close(); dec.terminate(); dec.wait()
enc.stdin.close(); enc.wait()
print("done", f - F0, "frames")
