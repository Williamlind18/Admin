#!/usr/bin/env python3
"""fmap.py SV ORIG OUT.json [win]: best original frame for each Swedish frame (36x64 grey thumbs, caption band masked).
Prints runs of constant offset (sv frame -> orig frame = sv + off)."""
import json, subprocess, sys
import numpy as np
sv, og, out = sys.argv[1], sys.argv[2], sys.argv[3]; win = int(sys.argv[4]) if len(sys.argv) > 4 else 300
def thumbs(p):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", "scale=36:64,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(b, np.uint8).reshape(-1, 64, 36).astype(np.float32).copy(); a[:, 42:53] = 0; return a
o, s = thumbs(og), thumbs(sv)
res = []
for i, f in enumerate(s):
    lo, hi = max(0, i - win), min(len(o), i + win + 1)
    d = np.abs(o[lo:hi] - f).mean((1, 2)); j = lo + int(d.argmin()); res.append([i, j, round(float(d.min()), 2)])
json.dump(res, open(out, "w"))
print("frames sv", len(s), "orig", len(o))
runs = []
for i, j, d in res:
    off = j - i
    if runs and runs[-1][2] == off: runs[-1][1] = i; runs[-1][3] = max(runs[-1][3], d)
    else: runs.append([i, i, off, d])
for a, b, off, d in runs:
    if b - a >= 2: print(f"sv {a}-{b} ({a/30:.2f}-{(b+1)/30:.2f}s) off {off} maxd {d}")
