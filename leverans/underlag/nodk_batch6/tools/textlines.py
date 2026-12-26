"""Print dark-text line boxes inside a rect of a frame. usage: textlines.py PNG x0,y0,x1,y1 [thr]"""
import sys, numpy as np, cv2
a = cv2.imread(sys.argv[1]); x0, y0, x1, y1 = map(int, sys.argv[2].split(",")); thr = int(sys.argv[3]) if len(sys.argv) > 3 else 120
g = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
m = (g < thr).astype(np.uint8)
rows = m.sum(1); y = 0; out = []
while y < len(rows):
    if rows[y] > 0:
        s = y
        while y < len(rows) and rows[y] > 0: y += 1
        cols = np.where(m[s:y].sum(0) > 0)[0]
        out.append((y0 + s, y0 + y - 1, x0 + cols.min(), x0 + cols.max()))
    y += 1
for r in out: print("y %d-%d (h %d) x %d-%d (w %d)" % (r[0], r[1], r[1] - r[0] + 1, r[2], r[3], r[3] - r[2] + 1))
