#!/usr/bin/python3
"""edgescan4.py cN ...: slutkontroll av klippkanterna i de låsta listorna. För varje klipps start läses 12 bildrutor (0,4 s),
för varje slut de 8 sista. Träff om det finns ett klipp i bilden (en topp i skillnaden mellan rutor i rad som är > 12 och
> 2,5 x medianen), eller en svart (< 14) eller vit (> 238) ruta. Arket chk/edges4_<c>.jpg visar rutorna för varje träff."""
import json, subprocess, sys, statistics, numpy as np
from PIL import Image, ImageDraw
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; FW, FH = 80, 142
def frames(src, t, n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', f'{B}/src/{src}.mp4', '-frames:v', str(n), '-vf', f'scale={FW}:{FH}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    k = FW * FH * 3
    return [np.frombuffer(b[i * k:(i + 1) * k], np.uint8).reshape(FH, FW, 3) for i in range(len(b) // k)]
for c in sys.argv[1:]:
    seen = {}; hits = []
    for H in ('H1', 'H2', 'H3'):
        for g in json.load(open(f'{B}/{c}/final/segs16_{H}.json')):
            if g['src'] in ('OFFER', 'HOLE'): continue
            end = g['in'] + g['dur'] * g['speed']
            for tag, t, n in (('start', g['in'], 12), ('slut', end - 0.27, 8)):
                k = (g['src'], tag, round(t, 2))
                if k in seen: continue
                seen[k] = 1; F = frames(g['src'], t, n)
                G = [f.astype(np.float32).mean(2) for f in F]
                d = [float(np.abs(a - b).mean()) for a, b in zip(G, G[1:])]
                if len(d) < 3: continue
                m = max(d); med = max(statistics.median(d), 1.5); lum = [float(x.mean()) for x in G]
                why = []
                if m > 12 and m > 2.5 * med: why.append(f'klipp efter ruta {d.index(m) + 1}')
                if min(lum) < 14: why.append('svart')
                if max(lum) > 238: why.append('vit')
                if why: hits.append((f"{c} {H} rad {g['line']} {g['src']}@{g['in']:.2f} (slut {end:.2f}, klippet {g.get('s0')}-{g.get('s1')}) {tag}: {', '.join(why)} {[round(x) for x in d]}", F, g, tag, why))
    print(c, len(seen), 'kanter;', len(hits), 'träffar')
    for s, F, g, tag, why in hits: print('  ', s)
    if hits:
        S = Image.new('RGB', (FW * 12 + 330, FH * len(hits)), (20, 20, 20)); D = ImageDraw.Draw(S)
        for j, (s, F, g, tag, why) in enumerate(hits):
            for i, f in enumerate(F): S.paste(Image.fromarray(f), (i * FW, j * FH))
            D.text((FW * 12 + 6, j * FH + 6), f"{s.split(' ')[1]} rad {g['line']} {tag}\n{g['src'][8:40]}@{g['in']:.2f}\n{', '.join(why)}", fill=(255, 255, 0))
        S.save(f'{B}/{c}/chk/edges4_{c}.jpg', quality=85)
    sys.stdout.flush()
