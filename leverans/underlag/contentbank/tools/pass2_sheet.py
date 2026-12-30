#!/usr/bin/env python3
"""pass2_sheet.py OUT.jpg "positive prompt" ["negative prompt"] --from motif,motif [--k 126]
A closer look at one motif: ranks the best-copy shots of the given motifs by CLIP (positive minus negative prompt)
and draws them large with their library row number (rNNNN). Corrections go into work/labels_pass2.txt as
"rNNNN motif" (one per line); build_bank.py applies them to the whole shot."""
import json, os, sys, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); BR = os.path.abspath(os.path.join(ROOT, '..', 'broll'))
a = sys.argv[1:]; out = a[0]; k = int(a[a.index('--k') + 1]) if '--k' in a else 126
frm = set(a[a.index('--from') + 1].split(',')); prompts = [x for x in a[1:] if not x.startswith('--') and x not in (a[a.index('--from') + 1], str(k))]
R = [json.loads(l) for l in open(f'{BR}/index.jsonl')]; E = np.load(f'{BR}/emb.npy').astype(np.float32); E /= np.linalg.norm(E, axis=1, keepdims=True)
B = [json.loads(l) for l in open(f'{ROOT}/bank.jsonl')]
row_of = {(r['source'], r['tile']): i for i, r in enumerate(R)}
import torch
from transformers import CLIPModel, CLIPTokenizer
m = CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(); tok = CLIPTokenizer.from_pretrained('openai/clip-vit-base-patch32')
with torch.no_grad():
    e = m.get_text_features(**tok(prompts, padding=True, return_tensors='pt')); e = e if torch.is_tensor(e) else e.pooler_output
    Tx = torch.nn.functional.normalize(e, dim=-1).numpy()
cand = [(b, row_of[(b['src'], b['tile'])]) for b in B if b['motiv'] in frm and b['bast']]
sc = [float(E[i] @ Tx[0] - (E[i] @ Tx[1] if len(Tx) > 1 else 0)) for _, i in cand]
top = [cand[j] for j in np.argsort(sc)[::-1][:k]]
fp = glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True); F = ImageFont.truetype(fp[0], 20)
COLS = 14; im = Image.new('RGB', (COLS * 144, ((len(top) + COLS - 1) // COLS) * 256), (20, 20, 20)); d = ImageDraw.Draw(im); sh = {}
for n, (b, i) in enumerate(top):
    if b['src'] not in sh: sh[b['src']] = Image.open(f"{BR}/sheets/{b['src']}.jpg")
    t = b['tile']; x, y = (n % COLS) * 144, (n // COLS) * 256
    im.paste(sh[b['src']].crop(((t % 16) * 144, (t // 16) * 256, (t % 16) * 144 + 144, (t // 16) * 256 + 256)), (x, y))
    d.rectangle([x + 2, y + 2, x + 84, y + 26], fill=(0, 0, 0)); d.text((x + 4, y + 3), f'r{i}', fill=(255, 255, 0), font=F)
    d.rectangle([x + 2, y + 232, x + 142, y + 254], fill=(0, 0, 0)); d.text((x + 4, y + 233), b['motiv'][:12], fill=(255, 255, 255), font=F)
im.save(out, quality=72); print(len(top), 'tiles', im.size)
