#!/usr/bin/env python3
"""search.py "english description" [-k 24] [--source NAME] [--out sheet.jpg] -> the shots in the b-roll library that
best match the description (CLIP text vs. image), one per shot, with a result sheet cut from sheets/<source>.jpg.
CLIP understands English best: translate the Swedish line into a short concrete picture description
("two drain hoses side by side, dirty brown water", "woman smelling a towel", "store shelf with detergent")."""
import json, os, sys, argparse, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('query', nargs='+'); ap.add_argument('-k', type=int, default=24)
ap.add_argument('--source'); ap.add_argument('--out', default=os.path.join(os.environ.get('BROLL_SCRATCH', '/tmp'), 'broll_search.jpg'))
a = ap.parse_args()
rows = [json.loads(l) for l in open(os.path.join(HERE, 'index.jsonl'), encoding='utf-8')]
E = np.load(os.path.join(HERE, 'emb.npy')).astype(np.float32)
import torch
from transformers import CLIPModel, CLIPProcessor
m = CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(); p = CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
with torch.no_grad():
    t = m.get_text_features(**p(text=[' '.join(a.query)], return_tensors='pt', padding=True))
    t = t if torch.is_tensor(t) else t.pooler_output
    q = torch.nn.functional.normalize(t, dim=-1).numpy()[0]
s = E @ q
order = np.argsort(-s); hits, seen = [], set()
for i in order:
    r = rows[i]
    if a.source and r['source'] != a.source: continue
    key = (r['source'], r['shot_t0'])
    if key in seen: continue
    seen.add(key); hits.append((float(s[i]), r))
    if len(hits) >= a.k: break
TW, TH, COLS = 144, 256, 16
cols = 8; out = Image.new('RGB', (cols * TW, ((len(hits) + cols - 1) // cols) * (TH + 30)), 'white'); d = ImageDraw.Draw(out)
for n, (sc, r) in enumerate(hits):
    sh = Image.open(os.path.join(HERE, 'sheets', r['source'] + '.jpg')); i = r['tile']
    tile = sh.crop(((i % COLS) * TW, (i // COLS) * TH, (i % COLS) * TW + TW, (i // COLS) * TH + TH))
    x, y = (n % cols) * TW, (n // cols) * (TH + 30); out.paste(tile, (x, y))
    d.text((x + 2, y + TH + 2), f"{n + 1}. {r['source']}", fill='black'); d.text((x + 2, y + TH + 15), f"{r['shot_t0']}-{r['shot_t1']} s  {sc:.2f}", fill='black')
    print(f"{n + 1:2d}. {sc:.3f}  {r['source']:<26} shot {r['shot_t0']:>7.2f}-{r['shot_t1']:<7.2f} ({r['kind']} {r['ref']})")
out.save(a.out, quality=85); print('sheet:', a.out)
