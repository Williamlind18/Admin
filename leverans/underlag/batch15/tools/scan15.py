#!/usr/bin/env python3
"""Find text left in the source shots the 15 batch 14 ads use. Frames are cut with the render's own crop."""
import json, os, re, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
B = '/tmp/claude-0/s/088234394265/scratchpad/b15'
OUT = f'{B}/scan/' + '_'.join(sys.argv[1:])
_OH = int(os.environ.get('OUT_H', '1920')); FIT = f'scale=1080:{_OH}:force_original_aspect_ratio=increase,crop=1080:{_OH},setsar=1,scale=540:{_OH//2}'
segs = {}
for c in sys.argv[1:]:
    SJ = json.load(open(f'{B}/{c}/sources.json'))
    for H in ['H1', 'H2', 'H3']:
        if not os.path.exists(f'{B}/{c}/build/segments_{H}.json'): continue
        for g in json.load(open(f'{B}/{c}/build/segments_{H}.json')):
            if g['src'] not in SJ: continue
            if os.environ.get('HOOKONLY') and (H == 'H1' or g['t0'] > 14): continue
            path = SJ[g['src']]['path']
            d = g['frames'] / 30 * g['speed']
            key = (path, round(g['in'], 2), round(d, 2))
            segs.setdefault(key, []).append(f"{c}{H}@{g['t0']:.1f}")
print('unique source segments', len(segs), file=sys.stderr)
jobs = []
for i, ((path, tin, d), uses) in enumerate(sorted(segs.items())):
    ts = [tin + 0.15] + [tin + k * 0.5 for k in range(1, int(d / 0.5) + 1) if k * 0.5 < d - 0.1]
    for t in ts: jobs.append((i, path, t, uses))
os.makedirs(f'{OUT}/fr', exist_ok=True)
def run(j):
    i, path, t, uses = j
    png = f'{OUT}/fr/{i:04d}_{t:.2f}.png'
    if not os.path.exists(png):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1', '-vf', FIT, png])
    if not os.path.exists(png): return None
    r = subprocess.run(['tesseract', png, '-', '--psm', '11', '-l', 'eng', 'tsv'], capture_output=True, text=True).stdout
    words = []
    for line in r.splitlines()[1:]:
        p = line.split('\t')
        if len(p) < 12: continue
        try: conf = float(p[10])
        except ValueError: continue
        w = p[11].strip()
        if conf >= 70 and len(w) >= 3 and re.fullmatch(r"[A-Za-z0-9ÅÄÖåäö'!?.,%-]+", w) and re.search(r'[A-Za-z]{3}', w):
            words.append((w, int(conf), int(p[6]), int(p[7])))
    return (i, os.path.basename(path), round(t, 2), uses[:3], words, png)
with ThreadPoolExecutor(1) as ex:
    res = [r for r in ex.map(run, jobs) if r]
hits = [r for r in res if r[4]]
json.dump(hits, open(f'{OUT}/hits_' + '_'.join(sys.argv[1:]) + '.json', 'w'), indent=0, ensure_ascii=False)
print('frames', len(res), 'frames with words', len(hits), file=sys.stderr)
