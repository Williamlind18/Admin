#!/usr/bin/env python3
"""Map each frame of an edit (A) to its frame in the original (B) by picture outside a band.
usage: align_frames.py A.mp4 B.mp4 OUT.json [--band 0.60-0.84]
Writes {"map": [j or -1 per frame of A], "dist": [...]}; -1 where no frame of B is close (new footage)."""
import sys, json, subprocess, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('out')
ap.add_argument('--band', default='0.60-0.84'); a = ap.parse_args()
TW, TH = 36, 64
def thumbs(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={TW}:{TH}:flags=area,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True).stdout
    x = np.frombuffer(r, np.uint8).reshape(-1, TH, TW).astype(np.float32)
    b0, b1 = (float(v) for v in a.band.split('-'))
    x[:, int(b0 * TH):int(b1 * TH) + 1] = 0
    x = x.reshape(len(x), -1)
    x -= x.mean(1, keepdims=True)
    x /= (np.linalg.norm(x, axis=1, keepdims=True) + 1e-6)
    return x
A = thumbs(a.a); B = thumbs(a.b)
best = np.zeros(len(A), int); bd = np.zeros(len(A))
for s in range(0, len(A), 500):
    S = A[s:s + 500] @ B.T            # cosine similarity
    best[s:s + 500] = S.argmax(1); bd[s:s + 500] = S.max(1)
# smooth: offset j-i is piecewise constant; take the median offset of a 9-frame window when it fits as well
off = best - np.arange(len(A))
m = best.copy()
for i in range(len(A)):
    w = off[max(0, i - 4):i + 5]
    o = int(np.median(w)); j = i + o
    if 0 <= j < len(B) and float(A[i] @ B[j]) >= bd[i] - 0.01: m[i] = j
m = [int(j) if bd[i] > 0.93 else -1 for i, j in enumerate(m)]
json.dump({'map': m, 'sim': [round(float(v), 4) for v in bd]}, open(a.out, 'w'))
print('frames', len(A), 'matched', sum(j >= 0 for j in m), 'median sim', float(np.median(bd)), file=sys.stderr)
