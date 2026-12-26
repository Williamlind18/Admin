#!/usr/bin/env python3
"""Find time spans where a localized delivery differs from the text-free source outside the caption band.
usage: ovscan.py A.mp4 B.mp4 CAPY [fps]"""
import sys, subprocess, numpy as np
a, b, capys = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")]; fps = float(sys.argv[4]) if len(sys.argv) > 4 else 2
W, H = 180, 320
def frames(p):
    cmd = ["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    d = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(d, np.uint8).reshape(-1, H, W).astype(np.int16)
A, B = frames(a), frames(b); n = min(len(A), len(B))
mask = np.ones((H, W), bool)
for capy in capys:
    c = int(capy * H); mask[max(0, c - 22):c + 22] = False
vals = []
for i in range(n):
    d = np.abs(A[i] - B[i]) > 40
    vals.append(d[mask].mean())
vals = np.array(vals); on = vals > 0.004
spans, s = [], None
for i, v in enumerate(on):
    if v and s is None: s = i
    if not v and s is not None: spans.append((s, i - 1)); s = None
if s is not None: spans.append((s, n - 1))
for s, e in spans:
    ys = np.where((np.abs(A[s:e+1] - B[s:e+1]) > 40).any(0) & mask)
    print(f"{s/fps:7.1f}-{(e+1)/fps:7.1f}  max {vals[s:e+1].max():.3f}  rows {ys[0].min()/H:.2f}-{ys[0].max()/H:.2f}" if len(ys[0]) else "")
