"""Masks for leftover Swedish caption pills (white rounded boxes centred on the frame, black text).
usage: pillmask6.py SRC OUT.json [--skip t0-t1,t0-t1] [--tol 14]"""
import sys, json, subprocess, numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
def opt(n, d): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
skips = [tuple(map(float, s.split("-"))) for s in opt("--skip", "").split(",") if s]; TOL = int(opt("--tol", 14))
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','json',src],capture_output=True,text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; fps = eval(o['r_frame_rate'])
pr = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
masks = {}; i = 0
while True:
    b = pr.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    t = i / fps
    if not any(a <= t <= c for a, c in skips):
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3); rects = []
        for thr in (215, 240):
            wh = (img.min(2) > thr).astype(np.uint8)
            wh = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(wh)
            for j in range(1, n):
                x, y, w, h, a = st[j]
                if not (0.02*H <= h <= 0.07*H and 0.08*W <= w <= 0.95*W and a >= 0.55*w*h): continue
                if abs(x + w / 2 - W / 2) > TOL: continue
                inner = img[y + 3:y + h - 3, x + 3:x + w - 3]
                if inner.size == 0 or (inner.max(2) < 90).mean() < 0.02: continue   # needs dark text inside
                rects.append([int(max(0, x - 6)), int(max(0, y - 6)), int(min(W, x + w + 6)), int(min(H, y + h + 6))])
        if rects: masks[i] = rects
    i += 1
full = {}
for f, r in masks.items():
    for g in (f - 1, f, f + 1):
        if 0 <= g < i: full.setdefault(g, []).extend(r)
json.dump({str(k): v for k, v in sorted(full.items())}, open(out, 'w'))
ys = [((r[1] + r[3]) / 2) / H for v in masks.values() for r in v]
print(src, 'frames', i, 'masked', len(full), 'y hist', np.histogram(ys, bins=np.arange(0, 1.01, 0.1))[0].tolist())
