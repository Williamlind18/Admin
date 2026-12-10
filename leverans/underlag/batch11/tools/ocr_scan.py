#!/usr/bin/env python3
"""ocr_scan.py -> OCR source frames of every footage segment used in c1..c5 H1..H3; lists readable words."""
import json, subprocess, os, re, glob
from io import BytesIO
from PIL import Image
import pytesseract
S = '/tmp/claude-0/s/088234394265/scratchpad'
V = '/home/user/Admin/leverans/underlag/textfri_vinnare'
VP = {'A': f'{V}/textfri_b4-C2.mp4', 'B': f'{V}/textfri_b1-C3.mp4', 'C': f'{V}/textfri_b5-C2.mp4',
      'D': f'{V}/textfri_b5.1-C3.mp4', 'E': f'{S}/c4/hf/hf_c4.mp4'}
uses = {}
for c in ('c1', 'c2', 'c3', 'c4', 'c5'):
    for H in ('H1', 'H2', 'H3'):
        p = f'{S}/{c}/build/segments_{H}.json'
        if not os.path.exists(p): continue
        for i, g in enumerate(json.load(open(p))):
            if g['src'] not in VP: continue
            a = g['in']; b = a + g['frames'] / 30 * g['speed']
            for t in sorted(set([round(a + 0.1, 1)] + [round(x, 1) for x in frange(a, b)] if False else [round(a + 0.1, 1), round((a + b) / 2, 1), round(b - 0.1, 1)])):
                uses.setdefault((g['src'], t), []).append(f'{c}{H}#{i}@{g["t0"]:.1f}')
print('frames', len(uses))
hits = []
for n, ((s, t), who) in enumerate(sorted(uses.items())):
    if n % 100 == 0: print('progress', n, flush=True)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', VP[s], '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    if not r.stdout: continue
    im = Image.open(BytesIO(r.stdout)).convert('L')
    d = pytesseract.image_to_data(im, output_type=pytesseract.Output.DICT, config='--psm 11')
    words = [w for w, cf in zip(d['text'], d['conf']) if re.fullmatch(r'[A-Za-zÅÄÖåäö]{4,}', w.strip() or '-') and float(cf) >= 75]
    if words:
        hits.append((s, t, words, who))
        print(s, t, words, who[:4], flush=True)
json.dump([[s, t, w, who] for s, t, w, who in hits], open(f'{S}/b11/ocr/hits.json', 'w'), indent=0)
