"""segsheet.py KEY BASE DIFF.txt OUT.jpg [cap_lo cap_hi] [--times t1,t2]: grid of Swedish|base pairs at each overlay segment."""
import sys, subprocess, ast, os
import numpy as np, cv2
k, base, dif, out = sys.argv[1:5]
lo, hi = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 and not sys.argv[5].startswith("--") else (0.68, 0.84)
times = None
if "--times" in sys.argv: times = [float(x) for x in sys.argv[sys.argv.index("--times") + 1].split(",")]
if times is None:
    rows = []
    for l in open(dif):
        p = l.split(None, 2)
        if len(p) < 3: continue
        b = [x for x in ast.literal_eval(p[2].strip()) if not (x[0] >= lo - 0.02 and x[1] <= hi + 0.02)]
        if b: rows.append(float(p[0]))
    segs = []
    for t in rows:
        if segs and t - segs[-1][1] <= 0.6: segs[-1][1] = t
        else: segs.append([t, t])
    times = [round((a + b) / 2 * 2) / 2 for a, b in segs]
def grab(p, t, w=200):
    r = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(t),"-i",p,"-frames:v","1","-vf",f"scale={w}:-2","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR)
tiles = []
for t in times:
    a, b = grab(f"sv/{k}.mp4", t), grab(base, t)
    if a is None or b is None: continue
    h = min(a.shape[0], b.shape[0]); pair = np.hstack([a[:h], np.full((h, 4, 3), 255, np.uint8), b[:h]])
    cv2.putText(pair, f"{t:.1f}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    tiles.append(pair)
cols = 3; H = max(t.shape[0] for t in tiles); Wt = max(t.shape[1] for t in tiles)
rows_ = [tiles[i:i+cols] for i in range(0, len(tiles), cols)]
img = np.vstack([np.hstack([np.pad(t, ((0, H - t.shape[0]), (0, Wt - t.shape[1] + 8), (0, 0)), constant_values=40) for t in r] +
                           [np.full((H, (Wt + 8) * (cols - len(r)), 3), 40, np.uint8)] * (cols > len(r))) for r in rows_])
cv2.imwrite(out, img, [cv2.IMWRITE_JPEG_QUALITY, 80]); print(out, len(tiles), times)
