#!/usr/bin/python3
"""outscan.py VIDEO SEGS.json: slutkontroll på den färdiga filmen. Hittar alla klipp i bilden (toppar i skillnaden mellan
bildrutor i rad) och jämför med klipplistans skarvar. Skriver ut bildbyten som inte står i listan, och markerar dem som
ligger inom 0,5 s efter en skarv (rest av ett annat klipp i början av ett klipp)."""
import json, subprocess, sys, statistics, numpy as np
v, segs = sys.argv[1], json.load(open(sys.argv[2])); W, H = 64, 114
b = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'fps=30,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
n = len(b) // (W * H); F = np.frombuffer(b[:n * W * H], np.uint8).reshape(n, H, W).astype(np.float32)
d = np.abs(F[1:] - F[:-1]).mean((1, 2))                       # d[i] = skillnad mellan ruta i och i+1; bildbyte vid (i+1)/30
exp = [g['t0'] for g in segs][1:]; off = [g['t0'] for g in segs if g['src'] == 'OFFER'] + [g['t0'] + g['dur'] for g in segs if g['src'] == 'OFFER']
cuts = []
for i in range(2, n - 3):
    loc = np.concatenate([d[max(0, i - 8):i], d[i + 1:i + 9]]); med = max(float(np.median(loc)), 1.2)
    if d[i] > 14 and d[i] > 3.5 * med and d[i] == d[max(0, i - 2):i + 3].max(): cuts.append(((i + 1) / 30, float(d[i]), med))
unexp = []
for t, m, med in cuts:
    near = min(exp, key=lambda e: abs(e - t))
    if abs(near - t) <= 0.075: continue
    after = [e for e in exp if 0 < t - e <= 0.5]
    unexp.append((t, m, 'REST?' if after else 'inuti klipp', next((g['line'] for g in segs if g['t0'] <= t < g['t0'] + g['dur']), -1), next((g['src'] for g in segs if g['t0'] <= t < g['t0'] + g['dur']), '')))
missed = [e for e in exp if not any(abs(e - t) <= 0.075 for t, _, _ in cuts)]
print(f"{v.split('/')[-1]}: {n} rutor, {len(cuts)} bildbyten hittade, {len(exp)} skarvar i listan, {len(missed)} skarvar utan tydligt bildbyte, {len(unexp)} bildbyten utanför listan")
for t, m, k, ln, src in unexp: print(f"   {t:7.2f} s  {k:12s} rad {ln:2d}  {src}  (topp {m:.0f})")
