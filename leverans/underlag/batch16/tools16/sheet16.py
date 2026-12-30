#!/usr/bin/python3
"""sheet16.py CONCEPT_DIR H [hook|body|all] -> chk/sheet16_<H>_<n>.jpg
Kontrollark: varje replik bredvid bilderna som ligger under den (mittbilden i varje klipp).
Ramfärg: vit = förälderns klipp, turkos = namngivet klipp (S/B), orange = ersättare ur banken, röd = saknas."""
import json, os, sys, subprocess, textwrap, glob
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1].rstrip('/'); H = sys.argv[2]; part = sys.argv[3] if len(sys.argv) > 3 else 'all'
SRCDIR = '/tmp/claude-0/s/088234394265/scratchpad/b16p/src'
segs = json.load(open(f'{W}/build/segs16_{H}.json')); sent = json.load(open(f'{W}/build/sent_{H}.json', encoding='utf-8'))
nh = sum(1 for s in sent if s.get('label') == H)
fp = glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True); F = ImageFont.truetype(fp[0], 15); Fs = ImageFont.truetype(fp[0], 11)
TW, TH = 80, 142; TXT = 300; NT = 5; RW = TXT + NT * (TW + 4) + 8; RH = TH + 22
COL = {'P': (255, 255, 255), 'S': (0, 220, 220), 'B': (0, 220, 220), 'ERS': (255, 150, 0), 'SAKNAS': (255, 0, 0), 'OFFER': (150, 150, 150)}
def grab(s):
    if s['src'] in ('OFFER', 'HOLE'): return Image.new('RGB', (TW, TH), (60, 60, 60) if s['src'] == 'OFFER' else (160, 0, 0))
    t = s['in'] + s['dur'] * s['speed'] / 2
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f"{SRCDIR}/{s['src']}.mp4", '-frames:v', '1', '-vf',
                        f'scale={TW}:{TH}:force_original_aspect_ratio=increase,crop={TW}:{TH}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return Image.frombytes('RGB', (TW, TH), r.stdout) if len(r.stdout) == TW * TH * 3 else Image.new('RGB', (TW, TH), (90, 0, 90))
import os
LN = {int(x) for x in os.environ.get('LINES', '').split(',') if x}
rows = []
for i, s in enumerate(sent):
    if part == 'hook' and i >= nh: continue
    if part == 'body' and i < nh: continue
    if part == 'lines' and i not in LN: continue
    mine = [x for x in segs if x['line'] == i]
    rows.append((i, s['text'], mine, s['end'] - s['start']))
PER = 26; n = 0
for k in range(0, len(rows), PER):
    sub = rows[k:k + PER]; half = (len(sub) + 1) // 2
    im = Image.new('RGB', (RW * 2 + 6, half * RH), (24, 24, 24)); d = ImageDraw.Draw(im)
    for j, (i, text, mine, dur) in enumerate(sub):
        x0 = (j // half) * (RW + 6); y0 = (j % half) * RH
        d.text((x0 + 4, y0 + 2), f"{'H' if i < nh else ''}{i:02d}  {dur:.1f}s", fill=(255, 255, 0), font=Fs)
        for li, l in enumerate(textwrap.wrap(text, 36)[:7]): d.text((x0 + 4, y0 + 18 + li * 18), l, fill=(235, 235, 235), font=F)
        if not mine: d.text((x0 + TXT + 6, y0 + 60), '(bilden fortsätter)', fill=(150, 150, 150), font=Fs)
        for m, s in enumerate(mine[:NT]):
            x = x0 + TXT + m * (TW + 4); im.paste(grab(s), (x, y0 + 2))
            d.rectangle([x, y0 + 2, x + TW - 1, y0 + 1 + TH], outline=COL.get(s['kind'], (255, 255, 255)), width=2)
            d.text((x + 2, y0 + TH + 5), f"{s['dur']:.1f}s {s['src'].replace('textfri_', '')[:6]}", fill=COL.get(s['kind'], (255, 255, 255)), font=Fs)
    out = f'{W}/chk/sheet16_{H}_{part}_{n}.jpg'; im.save(out, quality=82); print(out, im.size); n += 1
