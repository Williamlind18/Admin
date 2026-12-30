#!/usr/bin/python3
"""segscan16.py CONCEPT... -> scan16/<c>_tat.txt + scan16/<c>_tat_N.jpg
Tät sökning efter inbränd text i de klipp annonserna använder: en bild var 0,4:e sekund av varje klipp, beskuren som i renderingen,
nedre delen (45–92 % av höjden) läses med Tesseract. Två eller fler säkra ord = träff. Träffarna visas på kontaktark."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import numpy as np, pytesseract
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; SRC = f'{B}/src'; OUT = f'{B}/scan16'; os.makedirs(OUT, exist_ok=True)
W, H = 540, 960; Y0, Y1 = int(H * 0.45), int(H * 0.92)
def frames(src, a, b):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', f'{SRC}/{src}.mp4', '-vf',
                        f'fps=2.5,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(r) // (W * H * 3); return np.frombuffer(r, np.uint8)[:n * W * H * 3].reshape(n, H, W, 3)
def scan(job):
    src, a, b = job; out = []
    fr = frames(src, a, b)
    for i in range(len(fr)):
        band = Image.fromarray(fr[i][Y0:Y1]).convert('L').resize((W * 2, (Y1 - Y0) * 2))
        d = pytesseract.image_to_data(band, lang='eng', config='--psm 11', output_type=pytesseract.Output.DICT)
        ws = [d['text'][k].strip() for k in range(len(d['text'])) if d['text'][k].strip() and float(d['conf'][k]) >= 80 and len(re.sub(r'[^A-Za-zÅÄÖåäö]', '', d['text'][k])) >= 3]
        if len(ws) >= 2: out.append((a + i / 2.5, ' '.join(ws)[:60], Image.fromarray(fr[i]).resize((162, 288))))
    return job, out
for c in sys.argv[1:]:
    rng = {}
    for Hk in ('H1', 'H2', 'H3'):
        for g in json.load(open(f'{B}/{c}/final/segs16_{Hk}.json')):
            if g['src'] in ('OFFER', 'HOLE'): continue
            rng.setdefault(g['src'], []).append((g['in'], g['in'] + g['dur'] * g['speed'], f"{Hk} rad {g['line']}"))
    jobs = []; where = {}
    for src, rs in rng.items():
        rs.sort(); cur = None
        for a, b, w in rs:
            if cur and a <= cur[1] + 0.01: cur[1] = max(cur[1], b)
            else: cur = [a, b, w]; jobs.append(cur)
            where.setdefault((src, round(cur[0], 2)), w)
        jobs = [(src, x[0], x[1]) if isinstance(x, list) else x for x in jobs]
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(scan, jobs))
    tiles = []
    with open(f'{OUT}/{c}_tat.txt', 'w', encoding='utf-8') as f:
        for (src, a, b), hits in res:
            if not hits: continue
            f.write(f"{src} {a:.2f}-{b:.2f} [{where.get((src, round(a, 2)), '')}]: " + ' | '.join(f'{t:.1f} {w}' for t, w, _ in hits[:6]) + '\n')
            tiles.append((f"{src.replace('textfri_', '')[:13]}@{hits[0][0]:.1f}", hits[0][2], f"{len(hits)} bilder {where.get((src, round(a, 2)), '')}"))
    for k in range(0, len(tiles), 40):
        sub = tiles[k:k + 40]; sh = Image.new('RGB', (10 * 164, ((len(sub) + 9) // 10) * 312), (20, 20, 20)); dr = ImageDraw.Draw(sh)
        for i, (lab, im, wh) in enumerate(sub):
            x, y = (i % 10) * 164, (i // 10) * 312; sh.paste(im, (x, y)); dr.text((x + 2, y + 290), lab, fill='yellow'); dr.text((x + 2, y + 300), wh[:27], fill=(200, 200, 200))
        sh.save(f'{OUT}/{c}_tat_{k // 40}.jpg', quality=80)
    print(c, 'sammanhängande klipp', len(jobs), 'med text', len(tiles))
