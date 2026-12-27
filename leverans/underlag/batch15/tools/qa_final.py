#!/usr/bin/env python3
"""qa_final.py CONCEPT_DIR H -> qa/final_H.jpg (frames at hook, overlays, offer, end) + caption coverage."""
import json, sys, subprocess, importlib.util
from PIL import Image, ImageDraw
from io import BytesIO
W, H = sys.argv[1].rstrip('/'), sys.argv[2]
spec = importlib.util.spec_from_file_location('f', '/tmp/claude-0/s/088234394265/scratchpad/b11/finish.py')
B = f'{W}/build'; FIN = f'{B}/final_{H}.mp4'
sent = json.load(open(f'{B}/sent_{H}.json', encoding='utf-8')); cfg = json.load(open(f'{W}/finish.json', encoding='utf-8'))
takes = json.load(open(f'{W}/takes.json', encoding='utf-8')); _s = json.load(open(f'{W}/build/sent_{H}.json', encoding='utf-8')); nh = sum(1 for s in _s if s.get('label') == H) if 'label' in _s[0] else sum(1 for l in takes[0]['labels'] if l == H)
def resolve(tok):
    if isinstance(tok, (int, float)): return float(tok)
    if tok == 'hookend': return sent[nh - 1]['end'] + 0.25
    key, which, off = tok.split('|'); m = [s for s in sent if s['text'].startswith(key)]; return m[0][which] + float(off)
D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', FIN], capture_output=True, text=True).stdout)
segs = json.load(open(f'{B}/segments_{H}.json'))
offer = [g for g in segs if g['src'] == 'OFFER'][0]
ts = [1.0, sent[nh - 1]['end'] - 0.3]
for p, a, b in cfg['overlays'][1:]: ts.append((resolve(a) + resolve(b)) / 2)
ts += [offer['t0'] + offer['frames'] / 60, D - 0.5]
ims = []
for t in ts:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', FIN, '-frames:v', '1', '-vf', 'scale=270:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    im = Image.open(BytesIO(r.stdout)).convert('RGB'); ImageDraw.Draw(im).text((4, 4), f'{t:.1f}s', fill='yellow'); ims.append(im)
sh = Image.new('RGB', (270 * len(ims), ims[0].height), 'gray')
for i, im in enumerate(ims): sh.paste(im, (270 * i, 0))
import os; os.makedirs(f'{W}/qa', exist_ok=True); sh.save(f'{W}/qa/final_{H}.jpg')
L = open(f'{B}/cap_{H}/captions.ass', encoding='utf-8').read().split('\n')
def t2(x): h, m, s = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
ev = [(t2(l.split(',')[1]), t2(l.split(',')[2])) for l in L if l.startswith('Dialogue:')]
w = json.load(open(f'{B}/words_{H}.json', encoding='utf-8'))
miss = [x['text'] for x in w if not any(a <= x['start'] + 0.02 and b >= x['end'] - 0.05 for a, b in ev)]
segs_src = [g for g in segs if g['src'] not in ('OFFER', 'ENDCARD', 'END')]
print(f'{H}: {D:.1f}s, captions {len(ev)}, ord utan caption {len(miss)} {miss[:5]}, tempo {min(g["speed"] for g in segs_src):.2f}-{max(g["speed"] for g in segs_src):.2f}, frames at', [round(t, 1) for t in ts])
