"""Per-frame swap of the Swedish product photo (p_sv, possibly zooming) for p_no, from T0 to the end of the video.
Writes OUTDIR/%04d.png (full frames, opaque) and OUTDIR/spec.json (relabel format, pattern relative to OUTDIR/../..).
usage: prodseq.py VIDEO T0 OUTDIR"""
import json, os, subprocess, sys, numpy as np, cv2
src, t0, od = sys.argv[1], float(sys.argv[2]), sys.argv[3]
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a) / float(b)
sv = cv2.imread("assets/p_sv.png"); no = cv2.imread("assets/p_no.png")
cover = cv2.GaussianBlur(cv2.resize(no, (H, H))[:, (H - W) // 2:(H - W) // 2 + W], (0, 0), 30)
os.makedirs(od, exist_ok=True)
raw = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t0:.3f}","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
prev = 720; n = 0; start = None
for i, fr in enumerate(frames):
    best = None
    for sz in range(max(300, prev - 30), min(int(W * 1.6), prev + 30), 2):
        tpl = cv2.resize(sv, (sz, sz), interpolation=cv2.INTER_AREA)
        x0 = max(0, (sz - W) // 2); tplc = tpl[:, x0:x0 + min(W, sz)]
        r = cv2.matchTemplate(fr, tplc, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if best is None or mv > best[0]: best = (mv, sz, ml, x0)
    mv, sz, (x, y), x0 = best
    if mv < 0.85:
        if start is None: continue
        break
    if start is None: start = i
    prev = sz
    p = cv2.resize(no, (sz, sz), interpolation=cv2.INTER_AREA)[:, x0:x0 + min(W, sz)]
    img = cover.copy()
    y1, y2 = max(0, y), min(H, y + p.shape[0]); img[y1:y2, x:x + p.shape[1]] = p[y1 - y:y2 - y]
    cv2.imwrite(f"{od}/{n:04d}.png", img); n += 1
rel = os.path.relpath(od, os.path.dirname(os.path.dirname(od)))
json.dump(dict(items=[dict(kind="seq", pattern=f"{rel}/%04d.png", n=n, t0=round(t0 + start / fps, 3), t1=round(t0 + (start + n) / fps, 3))]), open(f"{od}/spec.json", "w"))
print("prod frames", n, "from", round(t0 + start / fps, 3))
