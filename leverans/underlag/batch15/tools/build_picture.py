#!/usr/bin/env python3
"""Picture track from an EDL: build_picture.py H1 [--fast]
Segments are cut from the text-free sources, scaled/cropped to 1080x1920 @30, with small speed changes so no
segment starts or ends on a sliver (<0.5 s) of another shot. Writes build/pic_<H>.mp4 and build/segments_<H>.json."""
import json, os, sys, subprocess, bisect
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = sys.argv[1]; FAST = '--fast' in sys.argv
FPS = 30
SJ = json.load(open(f'{W}/sources.json'))
SRC = {k: v['cuts'] for k, v in SJ.items()}
def vpath(k): return SJ[k]['path']
DUR = {}
cuts = {}
for k, n in SRC.items():
    cuts[k] = sorted(float(x) for x in open(f'{W}/cuts/{n}.txt') if x.strip())
    DUR[k] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                   vpath(k)], capture_output=True, text=True).stdout)
sent = json.load(open(f'{W}/build/sent_{H}.json'))
vo_end = sent[-1]['end'] + 0.30
END_STILL = float(os.environ.get('END_STILL', '2.5'))
total = vo_end + END_STILL
ents = []
for l in open(f'{W}/edl_{H}.txt'):
    l = l.split('#')[0].split()
    if not l: continue
    si, off, s, tin = int(l[0]), float(l[1]), l[2], float(l[3])
    t = 0.0 if (si == 0 and off <= 0) else sent[si]['start'] + off
    ents.append([t, s, tin])
ents.sort()
NOEND = bool(os.environ.get('NO_ENDCARD'))
END_T = total if NOEND else vo_end
dropped = [e for e in ents if e[0] >= END_T - 0.5]
if dropped: print('dropped (start after the end):', dropped)
ents = [e for e in ents if e[0] < END_T - 0.5]
ents.append([END_T, 'END', 0])
segs = []
for (t0, s, tin), (t1, _, _) in zip(ents, ents[1:]):
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    n = f1 - f0; D = n / FPS
    seg = {'t0': f0 / FPS, 'frames': n, 'src': s, 'in': tin, 'speed': 1.0}
    if s in SRC:
        C = cuts[s]
        # start: never start just before a cut (sliver at the start)
        j = bisect.bisect_right(C, tin)
        if j < len(C) and C[j] - tin < 0.5: tin = C[j] + 1 / FPS
        # if a cut is just before the requested in-point (inside 0.15 s), start after it
        if j > 0 and tin - C[j - 1] < 0.15: tin = C[j - 1] + 1 / FPS
        out = tin + D
        inside = [c for c in C if tin + 0.05 < c < out]
        sp = 1.0
        if inside and out - inside[-1] < 0.5:
            c = inside[-1]
            if (c - tin) / D >= 0.8: sp = (c - 1 / FPS - tin) / D
            else:
                nxt = [x for x in C if x > out]
                if nxt and (nxt[0] - tin) / D <= 1.25: sp = (nxt[0] - 1 / FPS - tin) / D
        if tin + D * sp > DUR[s] - 0.05: sp = (DUR[s] - 0.1 - tin) / D
        seg.update({'in': round(tin, 3), 'speed': round(sp, 4)})
    segs.append(seg)
# end still placeholder
if not NOEND: segs.append({'t0': round(vo_end * FPS) / FPS, 'frames': round(total * FPS) - round(vo_end * FPS), 'src': 'ENDCARD', 'in': 0, 'speed': 1})
os.makedirs(f'{W}/build/seg_{H}', exist_ok=True)
lst = []
for i, g in enumerate(segs):
    out = f'{W}/build/seg_{H}/{i:03d}.mp4'
    lst.append(out)
    key = f"{g['src']}_{g['in']:.3f}_{g['frames']}_{g['speed']:.4f}".replace('/', '_')
    cache = f'{W}/build/segcache/{key}.mp4'
    os.makedirs(f'{W}/build/segcache', exist_ok=True)
    if os.path.exists(out) and not os.environ.get('REDO'): continue
    if os.path.exists(cache) and not os.environ.get('REDO'):
        import shutil; shutil.copy(cache, out); continue
    OW, OH = int(os.environ.get('OUT_W', '1080')), int(os.environ.get('OUT_H', '1920'))
    vf_fit = f'scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH},setsar=1'
    if g['src'] in SRC:
        sp = g['speed']
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{g['in']:.3f}", '-t', f"{g['frames'] / FPS * sp + 0.5:.3f}",
               '-i', vpath(g['src']), '-an',
               '-vf', f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},{vf_fit}", '-frames:v', str(g['frames'])]
    else:
        img = f"{W}/gfx/{'offer' if g['src'] == 'OFFER' else 'endcard'}.png"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', img,
               '-vf', f'{vf_fit},format=yuv420p', '-frames:v', str(g['frames'])]
    cmd += ['-c:v', 'libx264', '-preset', 'ultrafast' if FAST else os.environ.get('SEG_PRESET', 'veryfast'), '-crf', '24' if FAST else '16',
            '-pix_fmt', 'yuv420p', '-r', str(FPS), out]
    subprocess.run(cmd, check=True)
    nf = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                             'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
    if nf != g['frames']:
        print('WARN frames', i, nf, g['frames'], g)
    else:
        import shutil; shutil.copy(out, cache)
with open(f'{W}/build/seg_{H}/list.txt', 'w') as f:
    for p in lst: f.write(f"file '{p}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/build/seg_{H}/list.txt',
                '-c', 'copy', f'{W}/build/pic_{H}.mp4'], check=True)
json.dump(segs, open(f'{W}/build/segments_{H}.json', 'w'), indent=0)
sp = [g['speed'] for g in segs if g['src'] in SRC]
print('segment', len(segs), 'längd', round(total, 2), 's, tempo min/max', min(sp), max(sp))
for i, g in enumerate(segs):
    if g['speed'] != 1.0: print('  ', i, g['src'], g['in'], 'tempo', g['speed'])
