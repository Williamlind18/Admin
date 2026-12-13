"""Compare clean/KEY_LANG.mp4 with sv/KEY.mp4 outside the caption band and card spans; list frames that differ."""
import json, subprocess, sys, numpy as np
KEY, LANG = sys.argv[1], sys.argv[2]
def th(p):
    b = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-vf', 'scale=36:64:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, 64, 36).astype(np.float32)
a, b = th(f'clean/{KEY}_{LANG}.mp4'), th(f'sv/{KEY}.mp4')
P = json.load(open(f'clean/{KEY}_plan.json'))
n = min(len(a), len(b)); m = np.ones(n, bool)
for x, y, _ in P['cardspans']: m[x:y] = False
for x, y in P['pill30']: m[x:y] = False
band = np.ones((64, 36), bool); band[int(0.60 * 64):int(0.90 * 64)] = False
d = np.abs(a[:n] - b[:n])[:, band].mean(1)
bad = np.where(m & (d > 6))[0]
print(KEY, LANG, 'frames', len(a), len(b), '| mean diff', d[m].mean().round(2), '| >6:', len(bad))
k = 0
while k < len(bad):
    j = k
    while j + 1 < len(bad) and bad[j + 1] - bad[j] <= 2: j += 1
    print(f'   {bad[k]/30:.2f}-{bad[j]/30:.2f} ({bad[j]-bad[k]+1} fr) max {d[bad[k]:bad[j]+1].max():.1f}')
    k = j + 1
