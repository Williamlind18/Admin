#!/usr/bin/python3
"""v42_masks2.py: tredje detektorn för video42 (vit pill i det fasta bandet, mätt som kolumnprofil) + union med de två andra."""
import json, subprocess, numpy as np
SRC = 'video42.mp4'; W, H = 720, 1280
P = {int(k): v for k, v in json.load(open('video42_pills.json')).items()}
M1 = {int(k): v for k, v in json.load(open('video42_masks.json')).items()}
pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
C = {}; i = 0
while True:
    b = pr.stdout.read(W * H)
    if len(b) < W * H: break
    g = np.frombuffer(b, np.uint8).reshape(H, W)
    core = g[810:842]                                           # pillrets kärna
    wh = (core > 212).mean(0)                                   # andel vitt per kolumn
    col = wh > 0.45
    # fyll hål upp till 10 px (bokstäver)
    idx = np.flatnonzero(col)
    if len(idx) >= 40:
        runs = []; s = idx[0]; p = idx[0]
        for x in idx[1:]:
            if x - p > 10: runs.append((s, p)); s = x
            p = x
        runs.append((s, p))
        best = None
        for a, b2 in runs:
            w = b2 - a + 1; cx = (a + b2) / 2
            if w < 40 or abs(cx - 360) > 70: continue
            seg = core[:, a:b2 + 1]; dk = (seg < 95).mean()
            if not (0.025 < dk < 0.45): continue                # text i pillret
            # över och under pillret ska det inte vara lika vitt (annars vit bakgrund: låt textdetektorn ta den)
            edge = ((g[792:798, a:b2 + 1] > 212).mean() + (g[856:862, a:b2 + 1] > 212).mean()) / 2
            if edge > 0.6 and w > 560: continue
            if best is None or w > best[1] - best[0]: best = (int(a), int(b2))
        if best: C[i] = [max(0, best[0] - 12), 794, min(W, best[1] + 12), 858]
    i += 1
N = i
M = {}
for k in range(N):
    r = []
    if k in C: r.append(C[k])
    r += [list(x) for x in P.get(k, [])]
    if k in M1 and k not in C and k not in P: r += M1[k]        # endast text: bara där inget annat fanns
    if k in C and C[k][2] - C[k][0] > 520:                       # kolumnprofilen har vuxit ihop med en vit bakgrund
        if k in P: r = [list(x) for x in P[k]]
        elif k in M1: r = [[M1[k][0][0] - 6, 794, M1[k][0][2] + 6, 858]]
    if r: M[k] = [int(max(0, min(a[0] for a in r))), int(max(786, min(a[1] for a in r))), int(min(W, max(a[2] for a in r))), int(min(866, max(a[3] for a in r)))]
O = {}
for k in range(N):
    if k in M or (any(j in M for j in range(k - 8, k)) and any(j in M for j in range(k + 1, k + 9))):
        near = [M[j] for j in (k - 1, k, k + 1) if j in M] or [M[j] for j in range(k - 8, k + 9) if j in M]
        O[str(k)] = [[min(a[0] for a in near), min(a[1] for a in near), max(a[2] for a in near), max(a[3] for a in near)]]
json.dump(O, open('video42_masks2.json', 'w'))
print('bildrutor', N, 'kolumnprofil', len(C), 'piller', len(P), 'masker', len(O), 'omaskade', N - len(O))
