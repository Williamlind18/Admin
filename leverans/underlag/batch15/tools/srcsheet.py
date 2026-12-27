#!/usr/bin/env python3
"""srcsheet.py SOURCE_NAME OUT.jpg [t0 t1] -> one small tile per library row of a source, with its time."""
import json, sys
from PIL import Image, ImageDraw
BR = '/home/user/Admin/leverans/underlag/broll'
n, out = sys.argv[1], sys.argv[2]; t0, t1 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, 1e9)
R = [json.loads(l) for l in open(f'{BR}/index.jsonl')]; R = [r for r in R if r['source'] == n and t0 <= r['t'] <= t1]
TW, TH, C = 144, 256, 16; w, h, cols = 96, 170, 15
sh = Image.open(f'{BR}/sheets/{n}.jpg'); im = Image.new('RGB', (cols * w, ((len(R) + cols - 1) // cols) * (h + 14)), 'white'); d = ImageDraw.Draw(im)
for i, r in enumerate(R):
    k = r['tile']; t = sh.crop(((k % C) * TW, (k // C) * TH, (k % C) * TW + TW, (k // C) * TH + TH)).resize((w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 14); im.paste(t, (x, y)); d.text((x + 2, y + h), f"{r['shot_t0']:.1f}", fill='black')
im.save(out, quality=80); print(n, len(R), im.size)
