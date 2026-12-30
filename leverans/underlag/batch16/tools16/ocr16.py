#!/usr/bin/python3
"""ocr16.py CONCEPT... -> scan16/<koncept>.txt + scan16/<koncept>_N.jpg: text som syns i klippen som annonserna använder (H1–H3).
Tre bildrutor per klipp, beskurna som i renderingen, läses med Tesseract. Träffar visas på kontaktark så att de kan bedömas:
förpackningar och skyltar i filmen är i sin ordning, inbrända textremsor och skyltar är det inte."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import pytesseract
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; SRC = f'{B}/src'; OUT = f'{B}/scan16'; os.makedirs(OUT, exist_ok=True)
FIT = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,scale=540:960'
def grab(src, t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f'{SRC}/{src}.mp4', '-frames:v', '1', '-vf', FIT, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return Image.frombytes('RGB', (540, 960), r.stdout) if len(r.stdout) == 540 * 960 * 3 else None
def ocr(job):
    src, tin, dur, sp = job; hits = []
    for f in (0.15, 0.5, 0.85):
        t = tin + dur * sp * f; im = grab(src, t)
        if im is None: continue
        big = im.resize((1080, 1920))
        d = pytesseract.image_to_data(big, lang='eng+swe', config='--psm 11', output_type=pytesseract.Output.DICT)
        ws = [(d['text'][i].strip(), d['conf'][i], d['top'][i]) for i in range(len(d['text'])) if d['text'][i].strip()]
        good = [w for w, c, y in ws if float(c) >= 72 and len(re.sub(r'[^A-Za-zÅÄÖåäö]', '', w)) >= 3]
        if len(good) >= 1: hits.append((t, ' '.join(good)[:60], im))
    return job, hits
for c in sys.argv[1:]:
    jobs = {}
    for H in ('H1', 'H2', 'H3'):
        p = f'{B}/{c}/build/segments_{H}.json'
        segs = json.load(open(p)) if os.path.exists(p) else [dict(g, frames=round(g['dur'] * 30)) for g in json.load(open(f'{B}/{c}/final/segs16_{H}.json'))]
        for g in segs:
            if g['src'] in ('OFFER', 'HOLE'): continue
            jobs.setdefault((g['src'], round(g['in'], 2), round(g['frames'] / 30, 2), g['speed']), []).append(f"{H} {g['t0']:.1f}s rad {g['line']}")
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(ocr, list(jobs)))
    flagged = [(j, h) for j, h in res if h]
    with open(f'{OUT}/{c}.txt', 'w', encoding='utf-8') as f:
        for (src, tin, dur, sp), hits in flagged:
            f.write(f"{src}@{tin} ({dur}s) [{'; '.join(jobs[(src, tin, dur, sp)][:3])}]: " + ' | '.join(f'{t:.1f}: {w}' for t, w, _ in hits) + '\n')
    tiles = [(f"{src.replace('textfri_', '')[:14]}@{tin:.0f}", hits[0][2], jobs[(src, tin, dur, sp)][0]) for (src, tin, dur, sp), hits in flagged]
    for k in range(0, len(tiles), 40):
        sub = tiles[k:k + 40]; sh = Image.new('RGB', (10 * 162, ((len(sub) + 9) // 10) * 306), (20, 20, 20)); dr = ImageDraw.Draw(sh)
        for i, (lab, im, where) in enumerate(sub):
            x, y = (i % 10) * 162, (i // 10) * 306; sh.paste(im.resize((160, 284)), (x, y)); dr.text((x + 2, y + 286), lab, fill='yellow'); dr.text((x + 2, y + 296), where[:26], fill=(200, 200, 200))
        sh.save(f'{OUT}/{c}_{k // 40}.jpg', quality=80)
    print(c, 'klipp', len(jobs), 'med läsbar text', len(flagged), '->', f'{OUT}/{c}.txt')
