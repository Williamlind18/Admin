#!/usr/bin/env python3
"""shotinfo.py SRC T [SRC T ...] -> the shot that contains T in that source (from cuts/), and how much is left after T."""
import json, sys, bisect, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(f'{W}/sources.json'))
a = sys.argv[1:]
for s, t in zip(a[::2], a[1::2]):
    t = float(t); C = [float(x) for x in open(f"{W}/cuts/{S[s]['cuts']}.txt") if x.strip()]
    j = bisect.bisect_right(C, t); lo = C[j-1] if j else 0.0; hi = C[j] if j < len(C) else 9999
    print(f'{s:4s} {t:7.2f}  shot {lo:7.2f}-{hi:7.2f}  left {hi - t:5.2f}  len {hi - lo:5.2f}')
