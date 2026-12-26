import subprocess, numpy as np, cv2, sys, json
src, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
W, H = 720, 1280; fps = 28.3
pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",str(t0),"-i",src,"-t",str(t1-t0),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
i = 0; out = []
while True:
    b = pr.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    m = (a.min(2) > 225).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    j = max(range(1, n), key=lambda j: st[j][4]) if n > 1 else None
    out.append([round(t0 + i / fps, 3)] + (list(map(int, st[j][:4])) if j else []))
    i += 1
for r in out[::3]: print(r)
