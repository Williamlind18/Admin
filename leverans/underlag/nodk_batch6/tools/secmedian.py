"""Temporal median of sv frames t0..t1 (every STEP frames), aligned by the white card bbox top-left to the first frame. usage: secmedian.py SRC t0 t1 OUT.png [step]"""
import subprocess, sys, numpy as np, cv2
src, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; step = int(sys.argv[5]) if len(sys.argv) > 5 else 4
W, H = 720, 1280
pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",str(t0),"-i",src,"-t",str(t1-t0),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
fr = []; i = 0; ref = None
while True:
    b = pr.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    if i % step == 0:
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        m = (a.min(2) > 225).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m); j = max(range(1, n), key=lambda j: st[j][4])
        x, y = st[j][0], st[j][1]
        if ref is None: ref = (x, y)
        M = np.float32([[1, 0, ref[0] - x], [0, 1, ref[1] - y]])
        fr.append(cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE))
    i += 1
cv2.imwrite(out, np.median(np.stack(fr), 0).astype(np.uint8)); print(out, len(fr), "ref", ref)
