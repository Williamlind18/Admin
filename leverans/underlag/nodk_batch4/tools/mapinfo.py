import json, sys, numpy as np
M = json.load(open(sys.argv[1])); d = np.array(M['dist']); f = np.array(M['frame']); si = np.array(M['src_idx'])
N = len(d); thr = float(sys.argv[2]) if len(sys.argv) > 2 else 28
lab = d > thr
runs = []; k = 0
while k < N:
    m = k
    while m < N and lab[m] == lab[k]: m += 1
    runs.append((k, m, bool(lab[k]))); k = m
for a, b, c in runs:
    if c or b - a < 3: print(f"{'CARD' if c else 'body'} {a/30:7.2f}-{b/30:7.2f} ({b-a} fr) dist {d[a:b].mean():.1f}")
mid = (d > 6) & (d <= thr)
print('frames with 6<dist<=thr:', int(mid.sum()), 'examples (s):', [round(x/30,2) for x in np.where(mid)[0][:20]])
print('sources used:', {M['srcs'][i]: int((si == i).sum()) for i in set(si.tolist())})
