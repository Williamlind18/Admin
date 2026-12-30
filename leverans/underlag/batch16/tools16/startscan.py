#!/usr/bin/python3
"""startscan.py cN ...: som edgescan4, men ser på hela första sekunden av varje klipp (30 bildrutor) med lägre tröskel
(topp > 12 och > 3 x medianen), och mäter färgmättnad (svartvit början). Arket chk/start_<c>.jpg visar var tredje ruta."""
import json, subprocess, sys, statistics, numpy as np
from PIL import Image, ImageDraw
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; FW, FH = 80, 142
def frames(src, t, n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', f'{B}/src/{src}.mp4', '-frames:v', str(n), '-vf', f'scale={FW}:{FH}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    k = FW * FH * 3
    return [np.frombuffer(b[i * k:(i + 1) * k], np.uint8).reshape(FH, FW, 3) for i in range(len(b) // k)]
def sat(f): f = f.astype(np.float32); return float((f.max(2) - f.min(2)).mean())
for c in sys.argv[1:]:
    seen = {}; hits = []
    for H in ('H1', 'H2', 'H3'):
        for g in json.load(open(f'{B}/{c}/final/segs16_{H}.json')):
            if g['src'] in ('OFFER', 'HOLE') or g['src'] == 'textfri_10_video45': continue
            k = (g['src'], round(g['in'], 2))
            if k in seen: continue
            seen[k] = 1; F = frames(g['src'], g['in'], 30)
            if len(F) < 12: continue
            G = [f.astype(np.float32).mean(2) for f in F]; d = [float(np.abs(a - b).mean()) for a, b in zip(G, G[1:])]
            m = max(d[12:]) if len(d) > 12 else 0; med = max(statistics.median(d), 1.5); why = []
            if m > 12 and m > 3 * med: why.append(f'bildbyte efter ruta {d.index(m) + 1}')
            s0, s1 = sat(F[1]), sat(F[-1])
            if s0 < 6 and s1 > 14: why.append(f'svartvit början (mättnad {s0:.0f} -> {s1:.0f})')
            if why: hits.append((f"{c} {H} rad {g['line']} {g['src']}@{g['in']:.2f}: {', '.join(why)}", F[::3], g, why))
    print(c, len(seen), 'klipp;', len(hits), 'träffar')
    for s, F, g, why in hits: print('  ', s)
    if hits:
        S = Image.new('RGB', (FW * 10 + 330, FH * len(hits)), (20, 20, 20)); D = ImageDraw.Draw(S)
        for j, (s, F, g, why) in enumerate(hits):
            for i, f in enumerate(F[:10]): S.paste(Image.fromarray(f), (i * FW, j * FH))
            D.text((FW * 10 + 6, j * FH + 6), f"{s.split(' ')[1]} rad {g['line']}\n{g['src'][8:40]}@{g['in']:.2f}\n" + '\n'.join(why), fill=(255, 255, 0))
        S.save(f'{B}/{c}/chk/start_{c}.jpg', quality=85)
    sys.stdout.flush()
