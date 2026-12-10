#!/usr/bin/env python3
"""shots_sheet.py -> one frame from the middle of every distinct source shot (between scene cuts) that any c1..c5
H1..H3 segment shows, also shots that only appear mid-segment; contact sheets b11/shots_N.jpg."""
import json, subprocess, os, bisect
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/s/088234394265/scratchpad'
V = '/home/user/Admin/leverans/underlag/textfri_vinnare'
VP = {'A': f'{V}/textfri_b4-C2.mp4', 'B': f'{V}/textfri_b1-C3.mp4', 'C': f'{V}/textfri_b5-C2.mp4',
      'D': f'{V}/textfri_b5.1-C3.mp4', 'E': f'{S}/c4/hf/hf_c4.mp4'}
CN = {'A': 'b4-C2', 'B': 'b1-C3', 'C': 'b5-C2', 'D': 'b5.1-C3'}
cuts = {k: sorted(float(x) for x in open(f'{S}/c1/cuts/{n}.txt') if x.strip()) for k, n in CN.items()}
cuts['E'] = [5, 10, 15, 20, 25, 30]
shots = {}
for c in ('c1', 'c2', 'c3', 'c4', 'c5'):
    for H in ('H1', 'H2', 'H3'):
        p = f'{S}/{c}/build/segments_{H}.json'
        if not os.path.exists(p): continue
        for g in json.load(open(p)):
            s = g['src']
            if s not in VP: continue
            a = g['in']; b = a + g['frames'] / 30 * g['speed']
            C = cuts[s]
            bounds = [a] + [x for x in C if a < x < b] + [b]
            for x, y in zip(bounds, bounds[1:]):
                if y - x < 0.08: continue
                j = bisect.bisect_right(C, (x + y) / 2)
                key = (s, C[j - 1] if j else 0.0)
                d = shots.setdefault(key, {'lo': x, 'hi': y, 'who': set()})
                d['lo'] = min(d['lo'], x); d['hi'] = max(d['hi'], y); d['who'].add(c)
f = ImageFont.truetype(f'{S}/fonts/Montserrat-Bold.ttf', 13)
tiles = []
for (s, c0), d in sorted(shots.items()):
    t = (d['lo'] + d['hi']) / 2
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', VP[s], '-frames:v', '1', '-vf', 'scale=150:-2',
                        '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    if not r.stdout: continue
    im = Image.open(BytesIO(r.stdout)).convert('RGB')
    tile = Image.new('RGB', (150, 268 + 30), 'white'); tile.paste(im.crop((0, 0, 150, min(im.height, 268))), (0, 0))
    dr = ImageDraw.Draw(tile)
    dr.text((2, 270), f"{s}{d['lo']:.1f}-{d['hi']:.1f}", font=f, fill='black')
    dr.text((2, 284), ','.join(sorted(d['who'])), font=f, fill='red')
    tiles.append(tile)
print('shots', len(tiles))
cols, rows = 12, 4
for k in range(0, len(tiles), cols * rows):
    part = tiles[k:k + cols * rows]
    sh = Image.new('RGB', (cols * 152, ((len(part) + cols - 1) // cols) * 300), 'grey')
    for n, t in enumerate(part): sh.paste(t, ((n % cols) * 152, (n // cols) * 300))
    sh.save(f'{S}/b11/shots_{k // (cols * rows) + 1}.jpg', quality=82)
    print('sheet', k // (cols * rows) + 1)
