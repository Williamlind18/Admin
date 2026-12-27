#!/usr/bin/env python3
"""remnant_text.py VIDEO OUT.json Y0 Y1 [MIN] -> frames where white-with-black-outline text is still visible in the band
(many sharp dark<->bright transitions along rows), with a padded box around them."""
import sys, json, subprocess, numpy as np, cv2
src, out, y0f, y1f = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); MIN = int(sys.argv[5]) if len(sys.argv) > 5 else 60
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',src],capture_output=True,text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; Y0, Y1 = int(y0f*H), int(y1f*H)
pr = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
res = {}; i = 0; counts = []
while True:
    b = pr.stdout.read(W*H)
    if len(b) < W*H: break
    g = np.frombuffer(b,np.uint8).reshape(H,W)[Y0:Y1].astype(np.int16)
    # dark stroke right next to bright fill (outline text): pixel <60 with a >215 pixel within 2 px horizontally
    dk = g < 60; br = g > 215
    near = np.zeros_like(br)
    for s in (1, 2):
        near[:, s:] |= br[:, :-s]; near[:, :-s] |= br[:, s:]
    hit = (dk & near).astype(np.uint8)
    hit = cv2.morphologyEx(hit, cv2.MORPH_CLOSE, np.ones((9, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(hit)
    rects = []; tot = 0
    for j in range(1, n):
        x, y, w, h, a = st[j]
        if a < 120 or h < 0.012*H or h > 0.07*H or w < 0.04*W: continue
        tot += a; rects.append([int(max(0,x-14)), int(max(0,Y0+y-12)), int(min(W,x+w+14)), int(min(H,Y0+y+h+12))])
    counts.append(tot)
    if rects and tot >= MIN:
        # one box around all text-like parts on the caption line
        res[i] = [[min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects)]]
    i += 1
json.dump({str(k): v for k, v in res.items()}, open(out, 'w'))
import itertools
ks = sorted(res); runs = []
for k, g in itertools.groupby(enumerate(ks), lambda x: x[1]-x[0]):
    g = list(g); runs.append((g[0][1], g[-1][1]))
print(src, 'frames', i, 'flagged', len(res), 'runs', len(runs))
for a, b in runs: print(f'  {a}-{b}  box {res[a][0]}')
