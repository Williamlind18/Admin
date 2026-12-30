#!/usr/bin/env python3
"""review_sheets.py [--all] -> ../work/review/*.jpg and an updated ../work/leaders.json
Step 1 of labelling. Frames that look alike share one "leader" frame; only leaders are looked at and labelled.
Without arguments it handles what is new in the b-roll library (after `../../broll/build_library.py`): a new frame
that looks like an existing leader takes its motif; the rest become new leaders, are numbered after the old ones and
drawn on review sheets (22 x 11 tiles, each with its number). Write their motifs at the end of
../work/labels_pass1.txt as "first-last motif" or "number motif", with "+t" after the motif when text or graphics
are burned into the picture, then run build_bank.py. --all redraws every leader (to check old labels)."""
import json, os, sys, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); BR = os.path.abspath(os.path.join(ROOT, '..', 'broll'))
SKIP = {'video47'}; CT, TT = 0.84, 0.40
R = [json.loads(l) for l in open(f'{BR}/index.jsonl')]; N = len(R)
E = np.load(f'{BR}/emb.npy').astype(np.float32); E /= np.linalg.norm(E, axis=1, keepdims=True)
lp = f'{ROOT}/work/leaders.json'
LD = json.load(open(lp)) if os.path.exists(lp) else {'seq': [], 'leader_of': {}, 'cluster': {}}
seq = LD['seq']; lo = {int(k): v for k, v in LD['leader_of'].items()}
sheets = {}
def tile(i, size=None):
    s = R[i]['source']
    if s not in sheets: sheets[s] = Image.open(f'{BR}/sheets/{s}.jpg')
    k = R[i]['tile']; t = sheets[s].crop(((k % 16) * 144, (k // 16) * 256, (k % 16) * 144 + 144, (k // 16) * 256 + 256))
    return t.resize(size) if size else t
def thumb(i):
    a = np.asarray(tile(i).convert('L').crop((14, 26, 130, 230)).resize((18, 32)), np.float32).ravel(); sd = a.std()
    a -= a.mean(); a /= np.linalg.norm(a) + 1e-6; return a if sd > 6 else a * 0
new = [i for i in range(N) if R[i]['source'] not in SKIP and i not in lo]
first_new = len(seq)
if new:
    L = list(seq); LE = np.zeros((len(L) + len(new), 512), np.float32); LT = np.zeros((len(L) + len(new), 576), np.float32)
    for j, i in enumerate(L): LE[j] = E[i]; LT[j] = thumb(i)
    for i in new:
        t = thumb(i); s = LE[:len(L)] @ E[i]; ok = (s > CT) & ((LT[:len(L)] @ t) > TT)
        if len(L) and ok.any(): lo[i] = L[int(np.argmax(np.where(ok, s, -1)))]
        else: LE[len(L)] = E[i]; LT[len(L)] = t; L.append(i); lo[i] = i
    seq = L
    json.dump({'seq': [int(x) for x in seq], 'leader_of': {str(k): int(v) for k, v in lo.items()}, 'cluster': LD.get('cluster', {})}, open(lp, 'w'))
todo = list(range(len(seq))) if '--all' in sys.argv else list(range(first_new, len(seq)))
print(len(new), 'new frames,', len(seq) - first_new, 'new leaders (numbers', first_new, 'to', len(seq) - 1, ')')
if todo:
    COLS, ROWS, TW, TH = 22, 11, 102, 181; per = COLS * ROWS
    fp = glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True); f = ImageFont.truetype(fp[0], 22) if fp else ImageFont.load_default()
    os.makedirs(f'{ROOT}/work/review', exist_ok=True)
    for sn in range((len(todo) + per - 1) // per):
        im = Image.new('RGB', (COLS * TW, ROWS * TH), (30, 30, 30)); d = ImageDraw.Draw(im)
        for n, gn in enumerate(todo[sn * per:(sn + 1) * per]):
            x, y = (n % COLS) * TW, (n // COLS) * TH; im.paste(tile(seq[gn], (TW, TH)), (x, y))
            d.rectangle([x + 3, y + 3, x + 62, y + 27], fill=(0, 0, 0)); d.text((x + 5, y + 3), str(gn), fill=(255, 255, 255), font=f)
        im.save(f"{ROOT}/work/review/n{todo[sn * per]:05d}.jpg", quality=70)
    print('sheets in work/review/')
