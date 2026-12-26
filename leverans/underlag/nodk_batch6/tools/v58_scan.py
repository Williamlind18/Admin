"""sv/v58 vs rel/tf08 per frame: fraction of differing pixels and their bbox -> v58w/scan.json"""
import subprocess, json, numpy as np, cv2, os
W, H = 720, 900
os.makedirs("v58w", exist_ok=True)
def rd(p):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
out = []
for i, (s, t) in enumerate(zip(rd("sv/v58.mp4"), rd("rel/tf08.mp4"))):
    d = (np.abs(cv2.resize(s, (180, 225)).astype(int) - cv2.resize(t, (180, 225)).astype(int)).max(2) > 45).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    ys, xs = np.where(d)
    out.append([round(float(d.mean()), 4)] + ([int(xs.min()) * 4, int(ys.min()) * 4, int(xs.max()) * 4 + 4, int(ys.max()) * 4 + 4] if len(ys) else []))
json.dump(out, open("v58w/scan.json", "w")); print(len(out))
