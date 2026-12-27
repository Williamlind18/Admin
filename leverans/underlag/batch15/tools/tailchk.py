#!/usr/bin/env python3
"""tailchk.py C... -> contact sheet of every used segment from the last 32 s of a source that has not been checked
before (frames already in tailchk/ count as checked). Run after xdup_seg (build/shown_H.json)."""
import json, subprocess, os, sys
from PIL import Image, ImageDraw
S = json.load(open('c1/sources.json')); D = json.load(open('src_dur.json'))
segs = set()
for c in sys.argv[1:]:
    for H in ['H1', 'H2', 'H3']:
        subprocess.run(['/usr/bin/python3', f'{c}/tools/xdup_seg.py', c, H], capture_output=True, env=dict(os.environ, NO_ENDCARD='1', END_STILL='1.6'))
        for t0, dur, s, x, txt in json.load(open(f'{c}/build/shown_{H}.json')):
            if s in D and len(s) == 1 and x + dur > D[s] - 32: segs.add((s, round(x, 2), round(x + dur, 2)))
tiles = []
for s, a, b in sorted(segs):
    fs = [f'tailchk/{s}_{t:.2f}.png' for t in (a + 0.12, (a + b) / 2, b - 0.12)]
    if os.path.exists(fs[0]): continue
    for t, f in zip((a + 0.12, (a + b) / 2, b - 0.12), fs):
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', S[s]['path'], '-frames:v', '1', '-vf', 'scale=150:-2', '-y', f])
        tiles.append((f'{s} {a:.1f}', f))
print('new segments', len(tiles) // 3)
if tiles:
    cols = 18; w = 150; h = max(Image.open(t[1]).height for t in tiles); rows = (len(tiles) + cols - 1) // cols
    im = Image.new('RGB', (cols * w, rows * (h + 14)), 'white'); d = ImageDraw.Draw(im)
    for i, (lab, f) in enumerate(tiles):
        x, y = (i % cols) * w, (i // cols) * (h + 14); im.paste(Image.open(f).convert('RGB'), (x, y + 14)); d.text((x + 2, y + 1), lab, fill='red')
    im.save('tailchk_new.jpg', quality=82); print(im.size)
