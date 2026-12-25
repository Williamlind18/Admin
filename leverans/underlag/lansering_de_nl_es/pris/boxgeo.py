"""boxgeo.py KEY BASE T x0,y0,x1,y1 [T ...]: white label rect (minAreaRect) where the Swedish differs from the base, plus text ink height."""
import sys, subprocess, json, numpy as np, cv2
k, base = sys.argv[1], sys.argv[2]; x0, y0, x1, y1 = map(int, sys.argv[4].split(","))
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",f"sv/{k}.mp4"],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]
def fr(p, t):
    b = subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",p,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)
for t in [float(sys.argv[3])] + [float(x) for x in sys.argv[5:]]:
    s, b = fr(f"sv/{k}.mp4", t), fr(base, t)
    m = np.zeros((H, W), np.uint8)
    white = (s.min(2) > 225) & (np.abs(s.astype(int) - b.astype(int)).max(2) > 35)
    m[y0:y1, x0:x1] = white[y0:y1, x0:x1]
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    j = max(range(1, n), key=lambda j: st[j][4]); ys, xs = np.where(lab == j)
    r = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
    bx, by, bw, bh = st[j][:4]; inner = s[by:by+bh, bx:bx+bw].max(2) < 90
    rows = np.where(inner.sum(1) > 2)[0]
    print(t, "center", [round(v, 1) for v in r[0]], "size", [round(v, 1) for v in r[1]], "ang", round(r[2], 1), "bbox", [int(bx), int(by), int(bw), int(bh)],
          "ink rows", (int(rows.min()), int(rows.max())) if len(rows) else None)
