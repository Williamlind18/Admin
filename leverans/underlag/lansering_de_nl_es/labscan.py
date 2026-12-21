#!/usr/bin/env python3
"""labscan.py SV ORIG T0 T1 [step]: white areas in SV that differ from ORIG (outside caption band), per sampled frame: bbox list."""
import sys, subprocess, json, numpy as np, cv2
sv, og, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); step = float(sys.argv[5]) if len(sys.argv) > 5 else 0.25
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",sv],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]
def grab(p, t):
    b = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.3f}","-i",p,"-frames:v","1","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(H,W,3)
t = t0
while t <= t1 + 1e-6:
    s, g = grab(sv, t), grab(og, t)
    d = (np.abs(s.astype(int)-g.astype(int)).max(2) > 40).astype(np.uint8)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV); white = ((hsv[:,:,2] > 200) & (hsv[:,:,1] < 45)).astype(np.uint8)
    d = cv2.dilate(d, np.ones((9,9),np.uint8)) & white
    d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((25,25),np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(d)
    comps = sorted([tuple(int(v) for v in st[j][:5]) for j in range(1,n) if st[j][4] > 0.004*W*H], key=lambda c: -c[4])[:3]
    print(f"{t:6.2f}", [(c[0],c[1],c[0]+c[2],c[1]+c[3]) for c in comps])
    t += step
