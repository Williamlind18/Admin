#!/usr/bin/env python3
"""labsheet.py SOURCE OUT.jpg [t_from t_to] -> the library tiles of one source with shot times written on them."""
import json, sys
from PIL import Image, ImageDraw
B = '/home/user/Admin/leverans/underlag/broll'
s = sys.argv[1]; out = sys.argv[2]
lo = float(sys.argv[3]) if len(sys.argv) > 3 else 0; hi = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
rows = [json.loads(l) for l in open(f'{B}/index.jsonl')]
r = sorted([x for x in rows if x['source'] == s and lo <= x['t'] <= hi], key=lambda x: x['tile'])
sh = Image.open(f'{B}/sheets/{s}.jpg'); TW, TH, C = 144, 256, 16; cols = 12
o = Image.new('RGB', (cols * TW, ((len(r) + cols - 1) // cols) * (TH + 16)), 'white'); d = ImageDraw.Draw(o)
for n, x in enumerate(r):
    i = x['tile']; t = sh.crop(((i % C) * TW, (i // C) * TH, (i % C) * TW + TW, (i // C) * TH + TH))
    X, Y = (n % cols) * TW, (n // cols) * (TH + 16); o.paste(t, (X, Y + 16))
    d.text((X + 2, Y + 2), f"{x['shot_t0']:.1f}-{x['shot_t1']:.1f} ({x['t']:.0f})", fill='red')
o.save(out, quality=80); print(out, len(r))
