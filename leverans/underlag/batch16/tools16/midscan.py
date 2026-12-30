#!/usr/bin/python3
"""midscan.py cN ...: letar klipp i källan INUTI varje klipp i de låsta listorna (banken kan ha missat ett klipp, så att ett
"klipp" i annonsen i själva verket är två). Läser varje klipp i källans bildtakt (64x114) och flaggar toppar i skillnaden mellan
bildrutor i rad som är > 20 och > 5 x medianen. Arket chk/mid_<c>.jpg visar tre rutor före och tre efter varje träff."""
import json, subprocess, sys, statistics, numpy as np
from PIL import Image, ImageDraw
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; FW, FH = 64, 114; K = FW * FH * 3
FPS = {}
def fps(src):
    if src not in FPS:
        a, b = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', f'{B}/src/{src}.mp4'],
                              capture_output=True, text=True).stdout.strip().split('/'); FPS[src] = float(a) / float(b)
    return FPS[src]
for c in sys.argv[1:]:
    seen = {}; hits = []
    for H in ('H1', 'H2', 'H3'):
        for g in json.load(open(f'{B}/{c}/final/segs16_{H}.json')):
            if g['src'] in ('OFFER', 'HOLE'): continue
            k = (g['src'], round(g['in'], 2), round(g['dur'] * g['speed'], 2))
            if k in seen: continue
            seen[k] = 1; n = int(g['dur'] * g['speed'] * fps(g['src']))
            b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{g['in']:.3f}", '-i', f"{B}/src/{g['src']}.mp4", '-frames:v', str(n), '-vf', f'scale={FW}:{FH}',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            F = [np.frombuffer(b[i * K:(i + 1) * K], np.uint8).reshape(FH, FW, 3) for i in range(len(b) // K)]
            G = [f.astype(np.float32).mean(2) for f in F]
            d = [float(np.abs(a - b2).mean()) for a, b2 in zip(G, G[1:])]
            if len(d) < 8: continue
            med = max(statistics.median(d), 1.5)
            for i in range(2, len(d) - 2):
                if d[i] > 20 and d[i] > 5 * med and d[i] == max(d[max(0, i - 3):i + 4]):
                    hits.append((f"{c} {H} rad {g['line']} {g['src']}@{g['in']:.2f} +{(i + 1) / fps(g['src']):.2f} s (av {g['dur'] * g['speed']:.2f}) topp {d[i]:.0f} median {med:.1f}", F[max(0, i - 2):i + 4], g))
    print(c, len(seen), 'klipp;', len(hits), 'träffar')
    for s, F, g in hits: print('  ', s)
    if hits:
        S = Image.new('RGB', (FW * 2 * 6 + 380, FH * 2 * len(hits)), (20, 20, 20)); D = ImageDraw.Draw(S)
        for j, (s, F, g) in enumerate(hits):
            for i, f in enumerate(F): S.paste(Image.fromarray(f).resize((FW * 2, FH * 2)), (i * FW * 2, j * FH * 2))
            D.text((FW * 12 + 6, j * FH * 2 + 6), s.split(' ', 1)[1].replace(' +', '\n+').replace(' textfri_', '\n').replace(' topp', '\ntopp'), fill=(255, 255, 0))
        S.save(f'{B}/{c}/chk/mid_{c}.jpg', quality=85)
    sys.stdout.flush()
