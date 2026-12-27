#!/usr/bin/env python3
"""edl_sheet.py DIR H OUT.jpg [from to] -> one frame per EDL entry (0.5 s in), labelled with time, source and sentence."""
import json, sys, subprocess, os
from PIL import Image, ImageDraw
W, H, out = sys.argv[1], sys.argv[2], sys.argv[3]
lo = float(sys.argv[4]) if len(sys.argv) > 4 else 0; hi = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
SJ = json.load(open(f'{W}/sources.json')); sent = json.load(open(f'{W}/build/sent_{H}.json'))
ents = []
for l in open(f'{W}/edl_{H}.txt'):
    l = l.split('#')[0].split()
    if not l: continue
    si, off, s, tin = int(l[0]), float(l[1]), l[2], float(l[3])
    t = 0.0 if (si == 0 and off <= 0) else sent[si]['start'] + off
    if lo <= t <= hi: ents.append((t, s, tin, sent[si]['text']))
ents.sort(); tw, th = 180, 320; cols = 8
o = Image.new('RGB', (cols * tw, ((len(ents) + cols - 1) // cols) * (th + 44)), 'white'); d = ImageDraw.Draw(o)
for n, (t, s, tin, txt) in enumerate(ents):
    x, y = (n % cols) * tw, (n // cols) * (th + 44)
    if s in SJ:
        p = f'/tmp/_es_{n}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{tin + 0.5:.2f}', '-i', SJ[s]['path'], '-frames:v', '1',
                        '-vf', f'scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}', p])
        if os.path.exists(p): o.paste(Image.open(p), (x, y + 44)); os.remove(p)
    d.text((x + 2, y + 2), f'{t:6.1f} {s} {tin}', fill='red'); d.text((x + 2, y + 16), txt[:30], fill='black'); d.text((x + 2, y + 29), txt[30:60], fill='black')
o.save(out, quality=80); print(out, len(ents))
