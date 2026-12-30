#!/usr/bin/python3
"""pic16.py CONCEPT_DIR H -> build/pic_<H>.mp4 + build/segments_<H>.json
Bildspåret ur den granskade klipplistan (final/segs16_<H>.json): varje klipp skärs ur sin textfria källa, skalas och beskärs
till 1080x1920 @ 30 bilder/s. Erbjudandebilden (gfx/offer.png) visas som stillbild. Sista klippet fyller ut till röstens slut + 1,6 s."""
import json, os, sys, subprocess, shutil
W = sys.argv[1].rstrip('/'); H = sys.argv[2]
SRCDIR = '/tmp/claude-0/s/088234394265/scratchpad/b16p/src'; FPS = 30; OW, OH = 1080, 1920
segs = json.load(open(f'{W}/final/segs16_{H}.json')); sent = json.load(open(f'{W}/build/sent_{H}.json', encoding='utf-8'))
total = sent[-1]['end'] + 0.30 + 1.6; NF = round(total * FPS)
os.makedirs(f'{W}/build/seg_{H}', exist_ok=True); os.makedirs(f'{W}/build/segcache', exist_ok=True)
vf_fit = f'scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH},setsar=1'
CROPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crops.json')))   # källa@klippstart -> andel av bildens nederkant som skärs bort (rest av gammal text)
out = []; lst = []; t = 0.0; warn = 0
for i, g in enumerate(segs):
    f0 = round(t * FPS); t += g['dur']; f1 = NF if i == len(segs) - 1 else min(NF, round(t * FPS)); n = f1 - f0
    if n <= 0: continue
    o = {'t0': f0 / FPS, 'frames': n, 'src': g['src'], 'in': g.get('in', 0), 'speed': g.get('speed', 1.0), 'line': g['line'], 'kind': g['kind']}
    out.append(o); p = f'{W}/build/seg_{H}/{i:03d}.mp4'; lst.append(p)
    key = f"{g['src']}_{o['in']:.3f}_{n}_{o['speed']:.4f}" + ('_c' if g['src'] != 'OFFER' and f"{g['src']}@{g.get('s0', 0):.2f}" in CROPS else ''); cache = f'{W}/build/segcache/{key}.mp4'
    if os.path.exists(cache): shutil.copy(cache, p); continue
    if g['src'] == 'OFFER':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', f'{W}/gfx/offer.png', '-vf', f'{vf_fit},format=yuv420p', '-frames:v', str(n)]
    else:
        sp = o['speed']; need = n / FPS * sp
        f_ = CROPS.get(f"{g['src']}@{g['s0']:.2f}"); cb = f'crop=iw:ih*{1 - f_}:0:0,' if f_ else ''
        if o['in'] + need > g['s1'] - 0.02: warn += 1; print(f"VARNING klipp {i} rad {g['line']} går {o['in'] + need - g['s1'] + 0.02:.2f} s över klippgränsen")
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{o['in']:.3f}", '-t', f'{need + 0.6:.3f}', '-i', f"{SRCDIR}/{g['src']}.mp4", '-an',
               '-vf', f'setpts=(PTS-STARTPTS)/{sp},fps={FPS},{cb}{vf_fit}', '-frames:v', str(n)]
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), p]
    subprocess.run(cmd, check=True)
    nf = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 0)
    if nf != n: warn += 1; print(f'VARNING klipp {i} fick {nf} bilder, skulle vara {n}', g['src'], o['in'])
    else: shutil.copy(p, cache)
with open(f'{W}/build/seg_{H}/list.txt', 'w') as f:
    for p in lst: f.write(f"file '{p}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/build/seg_{H}/list.txt', '-c', 'copy', f'{W}/build/pic_{H}.mp4'], check=True)
json.dump(out, open(f'{W}/build/segments_{H}.json', 'w'), indent=0)
shutil.rmtree(f'{W}/build/seg_{H}')
sp = [g['speed'] for g in out if g['src'] != 'OFFER']
print(f'klipp {len(out)}, bilder {sum(g["frames"] for g in out)} av {NF}, längd {total:.2f} s, tempo {min(sp):.2f}-{max(sp):.2f}, varningar {warn}')
