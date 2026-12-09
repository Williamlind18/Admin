import sys, os, json, subprocess, numpy as np, importlib.util, glob
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
spec = importlib.util.spec_from_file_location('s', f'{B}/tools/b10_shots.py'); s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
from cfg import *
bad = []
for ad in ADS:
    for j, (src, a, b, sp) in enumerate(fit(ad)):
        mj = f'{B}/shots/{ad}_{j}_masks.json'
        if not os.path.exists(f'{B}/shots/{ad}_{j}.mp4') or not os.path.exists(mj): continue
        old = json.load(open(mj))
        rules = [r for r in TEXT.get(src, []) if r[0] == 'pill']
        if not rules: continue
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', REL + src + '.mp4', '-t', f'{b - a:.3f}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        W, H = (1080, 1908) if src == 'video11' else (720, 1280)
        fr = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
        miss = 0
        for f, img in enumerate(fr):
            boxes = sum((s.pills(img, rr[1], W, H) for rr in rules), [])
            ob = old.get(str(f), [])
            for x0, y0, x1, y1 in boxes:
                area = (x1 - x0) * (y1 - y0); cov = 0
                for u0, v0, u1, v1 in ob:
                    cov = max(cov, max(0, min(x1, u1) - max(x0, u0)) * max(0, min(y1, v1) - max(y0, v0)))
                if cov < 0.85 * area: miss += 1; break
        print(ad, j, src, len(fr), 'frames with uncovered text:', miss, flush=True)
        if miss: bad.append(f'{ad}_{j}')
print('BAD', ' '.join(bad))
