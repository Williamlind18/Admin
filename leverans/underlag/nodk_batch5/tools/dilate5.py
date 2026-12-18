"""Temporal dilation of per-frame caption masks: each frame gets the union of the rects in the same row band within
+-R frames; writes only the frames whose rect grew (for a repair pass). usage: dilate5.py MASKS.json OUT.json [R] [--all]"""
import json, sys
M = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}; R = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 2
out = {}; grown = 0
for f, rs in M.items():
    new = []
    for r in rs:
        x0, y0, x1, y1 = r
        for d in range(-R, R + 1):
            for q in M.get(f + d, []):
                if abs((q[1] + q[3]) / 2 - (y0 + y1) / 2) < 20 and q[0] < x1 + 60 and q[2] > x0 - 60:
                    x0, x1 = min(x0, q[0]), max(x1, q[2])
        new.append([x0, y0, x1, y1])
    if any(n[0] < r[0] - 6 or n[2] > r[2] + 6 for n, r in zip(new, rs)):
        grown += 1; out[f] = new
    elif '--all' in sys.argv: out[f] = rs
json.dump({str(k): v for k, v in out.items()}, open(sys.argv[2], 'w')); print('frames', len(M), 'grown', grown)
