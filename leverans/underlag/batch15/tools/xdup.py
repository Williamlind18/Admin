#!/usr/bin/env python3
"""xdup.py CONCEPT_DIR... -> cross-source duplicate frames inside each hook's edit (same footage in two source files)."""
import json, os, sys, subprocess, numpy as np, itertools
CACHE = {}
def frames(path, a, b):
    k = (path, round(a, 2), round(b, 2))
    if k in CACHE: return CACHE[k]
    d = max(b - a, 0.05)
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', path, '-vf', 'fps=3,scale=24:42,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    F = np.frombuffer(out, np.uint8).astype(float).reshape(-1, 24 * 42)
    F = (F - F.mean(1, keepdims=True)) / (F.std(1, keepdims=True) + 1e-6)
    CACHE[k] = F; return F
for W in sys.argv[1:]:
    S = json.load(open(f'{W}/sources.json'))
    for H in ('H1', 'H2', 'H3'):
        subprocess.run(['/usr/bin/python3', f'{W}/tools/xdup_seg.py', W, H], capture_output=True, env=dict(os.environ, NO_ENDCARD='1', END_STILL='1.6'))
        sh = [e for e in json.load(open(f'{W}/build/shown_{H}.json')) if e[2] in S]
        P = [(e, frames(S[e[2]]['path'], e[3], e[3] + e[1])) for e in sh]
        hits = []
        for (e1, f1), (e2, f2) in itertools.combinations(P, 2):
            if e1[2] == e2[2] or not len(f1) or not len(f2): continue
            if {e1[2], e2[2]} <= {'A'}: continue
            c = (f1 @ f2.T) / f1.shape[1]
            if (c > 0.97).sum() >= 1 and c.max() > 0.975:
                hits.append((round(float(c.max()), 3), round(e1[0], 1), e1[2], round(e1[3], 2), e1[4][:28], round(e2[0], 1), e2[2], round(e2[3], 2), e2[4][:28]))
        print(os.path.basename(W), H, 'pieces', len(P), 'cross-source dup pairs', len(hits))
        for h in hits: print('   ', h)
