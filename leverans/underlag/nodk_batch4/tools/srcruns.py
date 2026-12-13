import json, sys, numpy as np
M = json.load(open(sys.argv[1])); si = np.array(M['src_idx']); f = np.array(M['frame']); d = np.array(M['dist'])
want = int(sys.argv[2]) if len(sys.argv) > 2 else 1
k = 0; N = len(si)
while k < N:
    if si[k] == want:
        m = k
        while m < N and si[m] == want: m += 1
        print(f"{M['srcs'][want]} {k/30:7.2f}-{m/30:7.2f} ({m-k}) src {f[k]}..{f[m-1]} dist {d[k:m].mean():.1f}")
        k = m
    else: k += 1
