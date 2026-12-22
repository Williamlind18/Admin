#!/usr/bin/env python3
"""shotsheet.py SOURCE OUT.jpg [T0 T1] [COLS]: the library's tiles for one source with shot times written on them."""
import sys, json, cv2, numpy as np
BR = '/home/user/Admin/leverans/underlag/broll'
src, out = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 12
rows = [json.loads(l) for l in open(f'{BR}/index.jsonl') if f'"source": "{src}"' in l]
sheet = cv2.imread(f'{BR}/sheets/{src}.jpg')
tiles = []
for r in rows:
    if r['shot_t1'] < t0 or r['shot_t0'] > t1: continue
    k = r['tile']; y, x = (k // 16) * 256, (k % 16) * 144
    t = sheet[y:y+256, x:x+144].copy()
    cv2.rectangle(t, (0, 0), (144, 22), (0, 0, 0), -1)
    cv2.putText(t, f"{r['shot_t0']:.2f}-{r['shot_t1']:.1f}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    tiles.append(t)
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
img = np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0, len(tiles), cols)])
cv2.imwrite(out, img, [cv2.IMWRITE_JPEG_QUALITY, 80]); print(out, img.shape)
