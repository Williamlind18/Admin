"""Scan sv/v62 vs tf/v62 frame by frame: per frame, the diff mask's row bands and their x extents. -> v62w/scan.json"""
import subprocess, json, numpy as np, cv2
W, H = 720, 1280
def rd(p):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
out = []
for i, (s, t) in enumerate(zip(rd("sv/v62.mp4"), rd("tf/v62.mp4"))):
    d = np.abs(s.astype(int) - t.astype(int)).max(2) > 60
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    rows = d.sum(1); bands = []; y = 0
    while y < H:
        if rows[y] > 3:
            y0 = y
            while y < H and rows[y] > 3: y += 1
            if y - y0 >= 6:
                cols = np.where(d[y0:y].sum(0) > 0)[0]
                bands.append([y0, y, int(cols.min()), int(cols.max()), int(d[y0:y].sum())])
        y += 1
    out.append(bands)
json.dump(out, open("v62w/scan.json", "w"))
print(len(out))
