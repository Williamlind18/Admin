"""pills2.py: video74 caption pills (white box, black text, centred on x=360, y ~960-1005).
Text-adjacency detector (dark pixels next to white) + pilldetect.json, symmetric around the centre, union with
neighbour frames, gap fill. usage: pills2.py SRC pills.json END_FRAME OUT.json"""
import sys, json, subprocess, numpy as np, cv2
src, pj, END, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
W, H = 720, 1280
Y0, Y1 = 826, 860
P = {int(k): v for k, v in json.load(open(pj)).items()}
pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
K = np.ones((7, 7), np.uint8)
half = {}
f = 0
while True:
    b = pr.stdout.read(W * H)
    if len(b) < W * H or f >= END: break
    g = np.frombuffer(b, np.uint8).reshape(H, W)
    band = g[Y0:Y1]
    white = cv2.dilate((band > 222).astype(np.uint8), K)
    tp = (band < 95) & (white > 0)
    tp[:6] = False; tp[-6:] = False
    col = tp.sum(0)
    xs = np.where(col >= 2)[0]
    hw = 0
    if len(xs):
        # grow from the centre outwards, stop at gaps > 34 px
        c = xs[np.argmin(np.abs(xs - 360))]
        if abs(c - 360) < 120:
            lo = hi = c
            for x in sorted(xs[xs < c], reverse=True):
                if lo - x > 34: break
                lo = x
            for x in sorted(xs[xs > c]):
                if x - hi > 34: break
                hi = x
            hw = max(360 - lo, hi - 360) + 26
    if f in P:
        for r in P[f]:
            hw = max(hw, 360 - r[0], r[2] - 360)
    if hw: half[f] = int(min(360, max(48, hw)))
    f += 1
pr.terminate()
# neighbour union and gap fill (<= 8 frames)
ks = sorted(half)
for a, b2 in zip(ks, ks[1:]):
    if 1 < b2 - a <= 8:
        for x in range(a + 1, b2): half[x] = max(half[a], half[b2])
M = {}
for f in sorted(half):
    h = max(half.get(g2, 0) for g2 in (f - 1, f, f + 1))
    M[str(f)] = [[max(0, 360 - h), 810, min(W, 360 + h), 874]]
json.dump(M, open(out, 'w'))
miss = [x for x in range(END) if str(x) not in M]
print('frames', f, 'masked', len(M), 'unmasked', len(miss), miss[:60])
