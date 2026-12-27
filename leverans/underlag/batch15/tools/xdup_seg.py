#!/usr/bin/env python3
"""edl_dry.py CONCEPT_DIR [H1] -> checks an edit list before rendering, the same way build_picture.py will cut it.
Reports (1) every source shot shown more than once (shots split at the source's scene cuts), (2) pacing: shots on
screen shorter than 1.0 s, windows of 2 s with 3+ cuts, average shot length, (3) stretched clips (speed < 0.85).
Sources: letters A-D = the text-free winners; extra letters from CONCEPT_DIR/sources.json {"F": "cutfile_name"}.
Cut files: CONCEPT_DIR/cuts/<name>.txt (one cut time per line)."""
import json, os, sys, bisect
W = sys.argv[1]; H = sys.argv[2] if len(sys.argv) > 2 else 'H1'; FPS = 30
SRC = {k: (v['cuts'] if isinstance(v, dict) else v) for k, v in json.load(open(f'{W}/sources.json')).items()}
cuts = {k: sorted(float(x) for x in open(f'{W}/cuts/{n}.txt') if x.strip()) for k, n in SRC.items() if os.path.exists(f'{W}/cuts/{n}.txt')}
sent = json.load(open(f'{W}/build/sent_{H}.json'))
vo_end = sent[-1]['end'] + 0.30
ents = []
for l in open(f'{W}/edl_{H}.txt'):
    l = l.split('#')[0].split()
    if not l: continue
    si, off, s, tin = int(l[0]), float(l[1]), l[2], float(l[3])
    t = 0.0 if (si == 0 and off <= 0) else sent[si]['start'] + off
    ents.append([t, s, tin, si])
ents.sort(); ents.append([vo_end + 1.6, 'END', 0, -1])
shots, shown, slow = {}, [], []
for (t0, s, tin, si), (t1, *_ ) in zip(ents, ents[1:]):
    if s not in cuts:
        shown.append((t0, t1 - t0, s, tin, '')); continue
    D = t1 - t0; C = cuts[s]
    j = bisect.bisect_right(C, tin)
    if j < len(C) and C[j] - tin < 0.5: tin = C[j] + 1 / FPS
    if j > 0 and tin - C[j - 1] < 0.15: tin = C[j - 1] + 1 / FPS
    out = tin + D
    inside = [c for c in C if tin + 0.05 < c < out]; sp = 1.0
    if inside and out - inside[-1] < 0.5:
        c = inside[-1]
        if (c - tin) / D >= 0.8: sp = (c - 1 / FPS - tin) / D
        else:
            nxt = [x for x in C if x > out]
            if nxt and (nxt[0] - tin) / D <= 1.25: sp = (nxt[0] - 1 / FPS - tin) / D
    if sp < 0.85: slow.append((round(t0, 1), s, round(tin, 1), round(sp, 2)))
    a, b = tin, tin + D * sp
    bounds = [a] + [x for x in C if a < x < b] + [b]
    for x, y in zip(bounds, bounds[1:]):
        if y - x < 0.03: continue
        k = bisect.bisect_right(C, (x + y) / 2)
        key = (s, round(C[k - 1], 2) if k else 0.0)
        txt = sent[si]['text'][:34] if si >= 0 else ''
        shots.setdefault(key, []).append((round(t0, 1), txt, x, y))
        shown.append((t0 + (x - a) / sp, (y - x) / sp, s, x, txt))
rep = {k: v for k, v in shots.items() if len(v) > 1}
shown.sort()
# merge consecutive entries that continue the same source shot (one segment split by the EDL, not a visible cut)
vis = []
for e in shown:
    if vis and vis[-1][2] == e[2] and abs(vis[-1][3] + vis[-1][1] - e[3]) < 0.15:
        vis[-1] = (vis[-1][0], vis[-1][1] + e[1], e[2], vis[-1][3], vis[-1][4])
    else: vis.append(e)
short = [v for v in vis if v[1] < 1.0]
starts = [v[0] for v in vis]
busy = []
for i, t in enumerate(starts):
    n = bisect.bisect_left(starts, t + 2.0) - i
    if n >= 3 and (not busy or t - busy[-1][0] > 2.0): busy.append((t, n))
print(f'{H}: {len(vis)} shots on screen, average {(vo_end + 1.6) / max(1, len(vis)):.2f} s, '
      f'{len(short)} shorter than 1.0 s, {len(busy)} windows of 2 s with 3+ cuts, {len(rep)} source shots repeated, {len(slow)} stretched')
loops = 0
for k, v in sorted(rep.items(), key=lambda x: x[1][0][0]):
    ov = any(min(v[i][3], v[j][3]) - max(v[i][2], v[j][2]) > 0.1 for i in range(len(v)) for j in range(i + 1, len(v)))
    far = max(u[0] for u in v) - min(u[0] for u in v) > 8
    tag = 'LOOP  ' if ov else ('REPEAT' if far else 'JUMP  ')
    loops += ov
    print(f'  {tag} {k[0]}{k[1]}:', ' | '.join(f'{t}s [{x:.1f}-{y:.1f}] {txt}' for t, txt, x, y in v))
print(f'  (LOOP = the same frames shown twice, REPEAT = same shot again later, JUMP = jump cut inside one shot; loops: {loops})')
for v in short: print(f'  SHORT  {v[0]:6.1f}s {v[1]:.2f}s {v[2]}{v[3]:.1f}  {v[4]}')
for t, n in busy: print(f'  BUSY   {t:6.1f}s {n} cuts in 2 s')
for t, s, tin, sp in slow: print(f'  SLOW   {t:6.1f}s {s}{tin} speed {sp}')

json.dump([list(e) for e in shown], open(f"{W}/build/shown_{H}.json", "w"))
