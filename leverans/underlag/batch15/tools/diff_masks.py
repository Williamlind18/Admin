#!/usr/bin/env python3
"""Masks where an edit (A) differs from its original (B) inside a caption band: blurred-out captions, Vmake smears.
usage: diff_masks.py A.mp4 B.mp4 ALIGN.json OUT.json --band 0.58-0.86 [--ranges used.json --key PATH] [--thr 30]
Works on half-size grey frames; B is held in memory (band only)."""
import sys, json, subprocess, argparse, numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('align'); ap.add_argument('out')
ap.add_argument('--band', default='0.58-0.86'); ap.add_argument('--ranges'); ap.add_argument('--key')
ap.add_argument('--thr', type=int, default=30); ap.add_argument('--maxh', type=float, default=0.10); ap.add_argument('--center', type=float, default=0.14); a = ap.parse_args()
def info(p):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                                   '-of', 'json', p], capture_output=True, text=True).stdout)['streams'][0]
    n, d = o['r_frame_rate'].split('/'); return o['width'], o['height'], float(n) / float(d)
W, H, FPS = info(a.a); w, h = W // 2, H // 2
b0, b1 = (float(v) for v in a.band.split('-')); y0, y1 = int(b0 * h), int(b1 * h); bh = y1 - y0
def frames(p):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    while True:
        buf = pr.stdout.read(w * h)
        if len(buf) < w * h: break
        yield np.frombuffer(buf, np.uint8).reshape(h, w)[y0:y1]
Bb = np.stack(list(frames(a.b)))
M = json.load(open(a.align))['map']
use = None
if a.ranges:
    use = [(int((s - 0.5) * FPS), int((e + 0.5) * FPS)) for s, e in json.load(open(a.ranges))[a.key]]
raw = {}
k = np.ones((5, 13), np.uint8)
for i, fa in enumerate(frames(a.a)):
    if (use and not any(s <= i <= e for s, e in use)) or M[i] < 0: continue
    fb = Bb[M[i]]
    d = cv2.absdiff(cv2.GaussianBlur(fa, (5, 5), 0), cv2.GaussianBlur(fb, (5, 5), 0)) > a.thr
    m = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_CLOSE, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    rs = []
    for j in range(1, n):
        x, y, ww, hh, ar = st[j]
        if ar < 120 or ww < 0.05 * w or hh > a.maxh * h or hh < 0.008 * h: continue
        if abs(x + ww / 2 - w / 2) > a.center * w: continue
        rs.append([int(max(0, 2 * x - 30)), int(max(0, 2 * (y0 + y) - 24)), int(min(W, 2 * (x + ww) + 30)), int(min(H, 2 * (y0 + y + hh) + 24))])
    if rs: raw[i] = rs
out = {}
for i, rs in raw.items():
    for g in (i - 1, i, i + 1):
        out.setdefault(g, []).extend(rs)
def merge(rs):
    rs = [list(r) for r in rs]; ch = True
    while ch:
        ch = False
        for p in range(len(rs)):
            for q in range(p + 1, len(rs)):
                A, B = rs[p], rs[q]
                if A[0] <= B[2] and B[0] <= A[2] and A[1] <= B[3] and B[1] <= A[3]:
                    rs[p] = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3])]; rs.pop(q); ch = True; break
            if ch: break
    return rs
json.dump({str(k): merge(v) for k, v in sorted(out.items()) if k >= 0}, open(a.out, 'w'))
print('frames with differences', len(raw), 'mask frames', len(out), file=sys.stderr)
