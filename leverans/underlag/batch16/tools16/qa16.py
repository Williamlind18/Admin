#!/usr/bin/python3
"""qa16.py CONCEPT_DIR H -> qa/final16_H.jpg (bildrutor: öppning, hookslut, tre ställen i kroppen, erbjudandet, slutet) och en rad med
längd, undertexttäckning, svarta bildrutor och klippstatistik för den färdiga filen build/gh_H.mp4."""
import json, sys, subprocess, os, re
from PIL import Image, ImageDraw
from io import BytesIO
W, H = sys.argv[1].rstrip('/'), sys.argv[2]; B = f'{W}/build'; FIN = f'{B}/gh_{H}.mp4'
sent = json.load(open(f'{B}/sent_{H}.json', encoding='utf-8')); segs = json.load(open(f'{B}/segments_{H}.json'))
nh = sum(1 for s in sent if s.get('label') == H)
D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', FIN], capture_output=True, text=True).stdout)
offer = [g for g in segs if g['src'] == 'OFFER']
ts = [0.5, sent[nh - 1]['end'] - 0.4, D * 0.25, D * 0.45, D * 0.65] + ([offer[0]['t0'] + 1.0] if offer else []) + [D - 2.5, D - 0.4]
ims = []
for t in ts:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', FIN, '-frames:v', '1', '-vf', 'scale=216:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    im = Image.open(BytesIO(r.stdout)).convert('RGB'); ImageDraw.Draw(im).text((4, 4), f'{t:.1f}s', fill='yellow'); ims.append(im)
sh = Image.new('RGB', (216 * len(ims), ims[0].height), 'gray')
for i, im in enumerate(ims): sh.paste(im, (216 * i, 0))
os.makedirs(f'{W}/qa', exist_ok=True); sh.save(f'{W}/qa/final16_{H}.jpg', quality=85)
L = open(f'{B}/cap_{H}/captions.ass', encoding='utf-8').read().split('\n')
def t2(x): h, m, s = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
ev = [(t2(l.split(',')[1]), t2(l.split(',')[2]), l.split(',,', 2)[-1]) for l in L if l.startswith('Dialogue:')]
w = json.load(open(f'{B}/words_{H}.json', encoding='utf-8'))
miss = [x['text'] for x in w if not any(a <= x['start'] + 0.02 and b >= x['end'] - 0.05 for a, b, _ in ev)]
nwords = [len(re.sub(r'\{[^}]*\}', '', t).split()) for _, _, t in ev]
bd = subprocess.run(['ffmpeg', '-v', 'info', '-i', FIN, '-an', '-vf', 'blackdetect=d=0.04:pix_th=0.12:pic_th=0.97', '-f', 'null', '-'], capture_output=True, text=True).stderr
black = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', bd)
cl = [g for g in segs if g['src'] != 'OFFER']; d = sorted(g['frames'] / 30 for g in cl[:-1])
vs = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', FIN], capture_output=True, text=True).stdout)['streams'][0]
print(f"{os.path.basename(W)} {H}: {D:.1f} s, {vs['width']}x{vs['height']} {vs['r_frame_rate']}, {os.path.getsize(FIN) / 1e6:.1f} MB | undertexter {len(ev)} (högst {max(nwords)} ord), ord utan undertext {len(miss)} {miss[:4]} | "
      f"klipp {len(cl)}, kortast {d[0]:.2f} s, median {d[len(d) // 2]:.2f} s, öppning {segs[0]['frames'] / 30:.2f} s | svarta partier {len(black)} {black[:4]}")
