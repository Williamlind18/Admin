"""segs.py DIFF.txt [cap_lo cap_hi]: merge added.py rows into time segments, ignoring bands inside the caption band."""
import sys, ast
lo, hi = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.68, 0.84)
rows = []
for l in open(sys.argv[1]):
    p = l.split(None, 2)
    if len(p) < 3: continue
    t, c, b = float(p[0]), float(p[1]), ast.literal_eval(p[2].strip())
    b = [x for x in b if not (x[0] >= lo - 0.02 and x[1] <= hi + 0.02)]
    if b: rows.append((t, c, b))
segs = []
for t, c, b in rows:
    if segs and t - segs[-1][1] <= 0.6: segs[-1][1] = t; segs[-1][2].extend(b); segs[-1][3] = max(segs[-1][3], c)
    else: segs.append([t, t, list(b), c])
for s0, s1, b, c in segs:
    y0 = min(x[0] for x in b); y1 = max(x[1] for x in b)
    print(f"{s0:6.1f}-{s1:6.1f}  y {y0:.2f}-{y1:.2f}  maxcover {c:.3f}  n={len(b)}")
