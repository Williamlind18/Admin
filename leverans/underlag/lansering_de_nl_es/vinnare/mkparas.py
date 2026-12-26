#!/usr/bin/env python3
"""Group sentences into paragraph takes of 5-8 sentences, cutting at the largest Swedish gaps (DP). usage: mkparas.py KEY [KEY...]"""
import json, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(f"{W}/paras.json"))
for k in sys.argv[1:]:
    R = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{k}.txt")]
    S = [float(r[1]) for r in R]; E = [float(r[2]) for r in R]; n = len(R)
    gap = [S[i + 1] - E[i] for i in range(n - 1)] + [99]
    lo, hi = (5, 8) if n >= 10 else (n, n)
    best = {0: (0, [])}
    for j in range(1, n + 1):
        cands = []
        for m in range(lo, hi + 1):
            i = j - m
            if i in best: cands.append((best[i][0] + gap[j - 1], best[i][1] + [list(range(i, j))]))
        if cands: best[j] = max(cands)
    if n not in best:  # fallback
        best[n] = (0, [list(range(i, min(i + 7, n))) for i in range(0, n, 7)])
    P[k] = best[n][1]; print(k, [len(g) for g in P[k]])
json.dump(P, open(f"{W}/paras.json", "w"))
