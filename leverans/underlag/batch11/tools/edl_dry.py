#!/usr/bin/env python3
"""edl_dry.py CONCEPT_DIR [H1] -> segment plan from edl_H.txt without rendering; lists every source shot used more
than once (shots split at scene cuts) with the times and lines."""
import json, os, sys, bisect, subprocess
W = sys.argv[1]; H = sys.argv[2] if len(sys.argv) > 2 else 'H1'; FPS = 30
V = '/home/user/Admin/leverans/underlag/textfri_vinnare'
SRC = {'A': 'b4-C2', 'B': 'b1-C3', 'C': 'b5-C2', 'D': 'b5.1-C3'}
S = '/tmp/claude-0/s/088234394265/scratchpad'
cuts = {k: sorted(float(x) for x in open(f'{S}/c1/cuts/{n}.txt') if x.strip()) for k, n in SRC.items()}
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
shots = {}
for (t0, s, tin, si), (t1, *_ ) in zip(ents, ents[1:]):
    if s not in SRC: continue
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
    a, b = tin, tin + D * sp
    bounds = [a] + [x for x in C if a < x < b] + [b]
    for x, y in zip(bounds, bounds[1:]):
        if y - x < 0.1: continue
        k = bisect.bisect_right(C, (x + y) / 2)
        key = (s, round(C[k - 1], 2) if k else 0.0)
        shots.setdefault(key, []).append((round(t0, 1), round(x, 1), sent[si]['text'][:34] if si >= 0 else ''))
rep = {k: v for k, v in shots.items() if len(v) > 1}
print(H, 'distinct shots', len(shots), 'repeated', len(rep))
for k, v in sorted(rep.items(), key=lambda x: x[1][0][0]):
    print(f'  {k[0]}{k[1]}:', ' | '.join(f'{t}s {txt}' for t, x, txt in v))
