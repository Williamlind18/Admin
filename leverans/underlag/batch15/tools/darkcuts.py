#!/usr/bin/env python3
"""darkcuts.py -> for every source in c1/sources.json, find short dark dips (fade to black, < 1.5 s) and add cut
points just before and after them to that source's cut file in cuts/, so no segment shows the dip."""
import json, subprocess, numpy as np, os
S = json.load(open('c1/sources.json')); rep = {}
done = set()
for k, v in S.items():
    cf = f"cuts/{v['cuts']}.txt"
    if cf in done or not os.path.exists(cf): continue
    done.add(cf)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v['path'], '-vf', 'fps=10,scale=16:28,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 16 * 28).astype(float).mean(1)
    dark = a < 28; runs = []; i = 0
    while i < len(a):
        if dark[i]:
            j = i
            while j + 1 < len(a) and dark[j + 1]: j += 1
            if (j - i + 1) / 10 <= 1.5 and i > 0: runs.append((i / 10, (j + 1) / 10))
            i = j + 1
        else: i += 1
    if not runs: continue
    old = [float(x) for x in open(cf) if x.strip()]
    add = [max(0, s - 0.3) for s, e in runs] + [e + 0.15 for s, e in runs]
    allc = sorted(set(round(t, 3) for t in old + add)); out = []
    for t in allc:
        if out and t - out[-1] < 0.12: continue
        out.append(t)
    open(cf, 'w').write('\n'.join(f'{t:.3f}' for t in out) + '\n')
    rep[k] = runs
for k, r in rep.items(): print(k, [(round(s, 1), round(e, 1)) for s, e in r])
