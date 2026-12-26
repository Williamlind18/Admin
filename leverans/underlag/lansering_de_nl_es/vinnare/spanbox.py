#!/usr/bin/env python3
"""Per-frame diff of A vs B in [t0,t1] outside caption bands; prints frame spans and bounding box in full-res pixels.
usage: spanbox.py A B t0 t1 capy[,capy] [thr]"""
import sys, subprocess, numpy as np
a, b, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); caps = [float(x) for x in sys.argv[5].split(",")]
thr = float(sys.argv[6]) if len(sys.argv) > 6 else 0.002
def wh(p):
    o = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])
W, H = wh(a); s = 2; w, h = W // s, H // s
def fr(p):
    d = subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-i",p,"-t",str(t1-t0),"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    return np.frombuffer(d,np.uint8).reshape(-1,h,w).astype(np.int16)
A, B = fr(a), fr(b); n = min(len(A), len(B))
mask = np.ones((h,w),bool)
for c in caps: cy=int(c*h); mask[max(0,cy-int(0.06*h)):cy+int(0.06*h)] = False
fps = 30000/1001 if "B4C2" in a else 30
on = []
for i in range(n):
    d = (np.abs(A[i]-B[i]) > 40) & mask
    on.append(d.mean() > thr)
idx = [i for i,v in enumerate(on) if v]
if not idx: print("none"); sys.exit()
ys, xs = np.where(np.any([(np.abs(A[i]-B[i])>40)&mask for i in idx],axis=0))
print(f"frames {len(idx)}: first t={t0+idx[0]/fps:.3f} last t={t0+(idx[-1]+1)/fps:.3f}; box x {xs.min()*s}-{(xs.max()+1)*s} y {ys.min()*s}-{(ys.max()+1)*s}")
runs=[]; st=idx[0]; pv=idx[0]
for i in idx[1:]:
    if i!=pv+1: runs.append((st,pv)); st=i
    pv=i
runs.append((st,pv)); print(" runs:", ", ".join(f"{t0+r0/fps:.2f}-{t0+(r1+1)/fps:.2f}" for r0,r1 in runs))
