#!/usr/bin/env python3
"""storyboard_sheet.py SOURCE OUT.jpg [t0 t1] -> every shot of one film in order, one tile per shot, labelled with
start time and length (red label = shorter than 1.5 s). Used to write a script against the pictures of a film."""
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); BR = os.path.abspath(os.path.join(ROOT, '..', 'broll'))
src, out = sys.argv[1], sys.argv[2]; t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
B = sorted([b for b in map(json.loads, open(f'{ROOT}/bank.jsonl')) if b['src'] == src and t0 <= b['t0'] < t1], key=lambda b: b['t0'])
fp = glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True); F = ImageFont.truetype(fp[0], 17)
COLS, TW, TH = 16, 126, 224; sh = Image.open(f'{BR}/sheets/{src}.jpg')
im = Image.new('RGB', (COLS * TW, ((len(B) + COLS - 1) // COLS) * (TH + 22)), (20, 20, 20)); d = ImageDraw.Draw(im)
for n, b in enumerate(B):
    t = b['tile']; x, y = (n % COLS) * TW, (n // COLS) * (TH + 22)
    im.paste(sh.crop(((t % 16) * 144, (t // 16) * 256, (t % 16) * 144 + 144, (t // 16) * 256 + 256)).resize((TW, TH)), (x, y))
    d.text((x + 3, y + TH + 1), f"{b['t0']:.1f}  {b['len']:.1f}s", fill=(255, 120, 120) if b['len'] < 1.5 else (255, 255, 255), font=F)
im.save(out, quality=72); print(len(B), 'shots', im.size)
