#!/usr/bin/env python3
"""Masks for caption text an earlier LaMa pass missed.
usage: remnant_masks.py ORIG VMAKE OURS OUT.json --band 0.55-0.92 [--ranges used_ranges.json --key PATH] [--diff ORIG2]
A pixel is text the earlier pass missed where Vmake changed the original (|orig-vmake| > 40) and our version still
equals the original (|orig-ours| < 18). Blobs in the band, padded 26 px (the pill reaches past the glyphs), are
merged with the neighbour frames' blobs. Only frames inside the used ranges (+0.5 s) get masks.
With --ours same as ORIG (no earlier pass) every Vmake change in the band counts."""
import sys, json, subprocess, argparse, numpy as np, cv2
ap = argparse.ArgumentParser()
ap.add_argument('orig'); ap.add_argument('vm'); ap.add_argument('ours'); ap.add_argument('out')
ap.add_argument('--band', default='0.55-0.92'); ap.add_argument('--ranges'); ap.add_argument('--key')
ap.add_argument('--pad', type=int, default=26); ap.add_argument('--thr', type=int, default=40)
ap.add_argument('--anytext', action='store_true', help='skip the dark-on-light test (white text with outline)')
ap.add_argument('--maxh', type=float, default=0.075); ap.add_argument('--center', type=float, default=0.07)
a = ap.parse_args()
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                'stream=width,height,r_frame_rate,nb_frames', '-of', 'json', a.orig],
                               capture_output=True, text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; n_, d_ = o['r_frame_rate'].split('/'); FPS = float(n_) / float(d_)
b0, b1 = (float(x) for x in a.band.split('-')); Y0, Y1 = int(b0 * H), int(b1 * H)
use = None
if a.ranges:
    R = json.load(open(a.ranges))[a.key]
    use = [(int((s - 0.5) * FPS), int((e + 0.5) * FPS)) for s, e in R]
def inuse(f): return use is None or any(s <= f <= e for s, e in use)
def rd(p):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-'],
                            stdout=subprocess.PIPE)
same = a.ours == a.orig
P = [rd(a.orig), rd(a.vm)] + ([] if same else [rd(a.ours)])
N = W * H * 3
raw = {}
f = 0
k5 = np.ones((9, 25), np.uint8)
while True:
    bufs = [p.stdout.read(N) for p in P]
    if any(len(b) < N for b in bufs): break
    if inuse(f):
        im = [np.frombuffer(b, np.uint8).reshape(H, W, 3)[Y0:Y1].astype(np.int16) for b in bufs]
        dv = np.abs(im[0] - im[1]).max(2) > a.thr
        if not same:
            dv &= ~cv2.dilate((np.abs(im[0] - im[2]).max(2) > 18).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        m = cv2.morphologyEx(dv.astype(np.uint8), cv2.MORPH_CLOSE, k5)
        nn, lab, st, _ = cv2.connectedComponentsWithStats(m)
        rects = []
        for j in range(1, nn):
            x, y, w, h, ar = st[j]
            if ar < 250 or h > a.maxh * H or h < 0.012 * H or w < 0.04 * W: continue
            if abs(x + w / 2 - W / 2) > a.center * W: continue          # captions are centred; packaging seldom is
            reg = im[0][y:y + h, x:x + w]
            lo = (reg.max(2) < 90).mean(); hi = (reg.min(2) > 195).mean()
            if not a.anytext and (lo < 0.04 or hi < 0.15): continue  # dark text on a light pill
            rects.append([int(max(0, x - a.pad)), int(max(0, Y0 + y - 22)), int(min(W, x + w + a.pad)), int(min(H, Y0 + y + h + 22))])
        if rects: raw[f] = rects
    f += 1
for p in P: p.kill()
out = {}
for fr in raw:
    for g in (fr - 1, fr, fr + 1):
        if g < 0 or g >= f: continue
        out.setdefault(g, []).extend(raw[fr])
def merge(rs):
    rs = [list(r) for r in rs]; ch = True
    while ch:
        ch = False
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                A, B = rs[i], rs[j]
                if A[0] <= B[2] and B[0] <= A[2] and A[1] <= B[3] and B[1] <= A[3]:
                    rs[i] = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3])]; rs.pop(j); ch = True; break
            if ch: break
    return rs
out = {str(k): merge(v) for k, v in sorted(out.items())}
json.dump(out, open(a.out, 'w'))
print(f'frames read {f}, frames with remnants {len(raw)}, mask frames {len(out)}', file=sys.stderr)
