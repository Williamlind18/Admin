"""Find where the Swedish product photo (p_sv) sits in a frame (scale+position by template matching) and build a
full-frame NO/DA replacement: p_no at the same place over a blurred cover of p_no.  usage: prodswap.py VIDEO T OUT.png"""
import subprocess, sys, numpy as np, cv2
src, t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
b = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(t),"-i",src,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
fr = cv2.imdecode(np.frombuffer(b,np.uint8),1); H, W = fr.shape[:2]
sv = cv2.imread("assets/p_sv.png"); no = cv2.imread("assets/p_no.png")
best = None
for s in np.arange(0.5, 1.6, 0.02):
    sz = int(W * s)
    if sz > H or sz < 50: continue
    tpl = cv2.resize(sv, (sz, sz), interpolation=cv2.INTER_AREA)
    if sz > W:  # crop template horizontally to the frame width
        x0 = (sz - W) // 2; tplc = tpl[:, x0:x0 + W]
    else:
        tplc = tpl
    r = cv2.matchTemplate(fr, tplc, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
    if best is None or mv > best[0]: best = (mv, sz, ml, tplc.shape[1] != sz)
mv, sz, (x, y), cropped = best
print("match", round(mv, 3), "size", sz, "at", x, y, "cropped", cropped)
cover = cv2.resize(no, (max(W, H), max(W, H)))[:H, (max(W, H) - W) // 2:(max(W, H) - W) // 2 + W] if H >= W else None
cover = cv2.GaussianBlur(cv2.resize(no, (H, H))[:, (H - W) // 2:(H - W) // 2 + W], (0, 0), 30)
img = cover.copy()
p = cv2.resize(no, (sz, sz), interpolation=cv2.INTER_AREA)
if cropped:
    x0 = (sz - W) // 2; p = p[:, x0:x0 + W]; x = 0
img[y:y + p.shape[0], x:x + p.shape[1]] = p
cv2.imwrite(out, img)
