#!/usr/bin/env python3
"""What did the Swedish delivery add on top of the release original? Diff at 2 fps (scaled to 360 px wide).
usage: added.py SV.mp4 ORIG.mp4 [offset_s]  -> rows: time, cover, bbox (in SV pixels), vertical histogram of the diff"""
import sys, subprocess, json, numpy as np, cv2
sv, og = sys.argv[1], sys.argv[2]; off = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",sv],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; s = 360 / W; w, h = 360, int(H*s)//2*2
def fr(p, ss=0.0):
    cmd = ["ffmpeg","-nostdin","-v","error"] + (["-ss", str(ss)] if ss else []) + ["-i",p,"-vf",f"fps=2,scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(w*h)
        if len(b) < w*h: break
        yield np.frombuffer(b,np.uint8).reshape(h,w).astype(int)
rows = []
for i,(a,b) in enumerate(zip(fr(sv), fr(og, off))):
    d = (np.abs(a-b) > 45).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
    if d.mean() < 0.002: continue
    ys, xs = np.where(d)
    prof = d.mean(1)
    bands = []
    on = prof > 0.02
    j = 0
    while j < h:
        if on[j]:
            k = j
            while k < h and on[k]: k += 1
            if k - j >= 3: bands.append((round(j/h,3), round(k/h,3)))
            j = k
        else: j += 1
    rows.append((i/2, round(float(d.mean()),3), bands))
for t, c, b in rows: print(f"{t:6.1f} {c:.3f} {b}")
