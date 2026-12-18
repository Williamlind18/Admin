#!/usr/bin/env python3
"""Track a Swedish text block by multi-scale template matching and (1) add its box to a LaMa mask file,
(2) write overlay frames that paste a ready-made NO/DA layer at the same centre and scale (overlay_bake format).
usage: trackpaste5.py SRC SPEC.json LANG OUTDIR [--masks MASKS.json] [--only NAME]
SPEC items: {name, t0, t1, ref, box [x0,y0,x1,y1] (Swedish text in the ref frame), roi, thr, sc [...],
             pad (mask padding px, 8), layer {no: png, da: png}, light (match on inverted gray)}"""
import json, os, subprocess, sys
import numpy as np, cv2
src, specp, lang, od = sys.argv[1:5]
mk = sys.argv[sys.argv.index('--masks') + 1] if '--masks' in sys.argv else None
only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                               '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; FPS = eval(o['r_frame_rate'])
def grab(f0, n):
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', src, '-frames:v', str(n), '-f', 'rawvideo',
                          '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
    return out
M = {int(k): v for k, v in json.load(open(mk)).items()} if mk and os.path.exists(mk) else {}
os.makedirs(od, exist_ok=True)
sp = os.path.join(od, 'spec.json'); so = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
for it in json.load(open(specp))['items']:
    if only and it['name'] != only: continue
    if it.get('chan') == 'sat': gr = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[:, :, 1]
    else: gr = lambda im: (255 - cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)) if it.get('light') else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    rf = int(round(it['ref'] * FPS)); ref = gr(grab(rf, 1)[0])
    x0, y0, x1, y1 = it['box']; T = ref[y0:y1, x0:x1]; tw, th = x1 - x0, y1 - y0
    lay = cv2.imread(it['layer'][lang], cv2.IMREAD_UNCHANGED) if it.get('layer') else None
    f0, f1 = int(round(it['t0'] * FPS)), int(round(it['t1'] * FPS))
    rx0, ry0, rx1, ry1 = it.get('roi', [0, 0, W, H]); thr = it.get('thr', 0.6); pad = it.get('pad', 8)
    d = os.path.join(od, it['name']); os.makedirs(d, exist_ok=True)
    for fn in os.listdir(d): os.remove(os.path.join(d, fn))
    hits = 0; track = []
    for i, fr in enumerate(grab(f0, f1 - f0)):
        g = gr(fr); sub = g[ry0:ry1, rx0:rx1]; best = None
        for s in it.get('sc', [0.88, 0.94, 1.0, 1.06, 1.12]):
            w_, h_ = int(round(tw * s)), int(round(th * s))
            if w_ >= sub.shape[1] or h_ >= sub.shape[0]: continue
            r = cv2.matchTemplate(sub, cv2.resize(T, (w_, h_), interpolation=cv2.INTER_AREA), cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            if best is None or mv > best[0]: best = (mv, ml[0] + rx0, ml[1] + ry0, w_, h_, s)
        if (not best or best[0] < thr) and it.get('prefix'):   # sliding in from the right edge: match the left part only
            pw = int(tw * it['prefix']); Tp = T[:, :pw]
            r = cv2.matchTemplate(sub, Tp, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
            if mv >= it.get('thrp', 0.7): best = (mv, ml[0] + rx0, ml[1] + ry0, tw, th, 1.0)
        out = np.zeros((H, W, 4), np.uint8)
        if best and best[0] >= thr:
            mv, x, y, w_, h_, s = best; hits += 1; track.append((f0 + i, round(mv, 3), x, y, round(s, 2)))
            if mk is not None:
                M.setdefault(f0 + i, []).append([max(0, x - pad), max(0, y - pad), min(W, x + w_ + pad), min(H, y + h_ + pad)])
            if lay is not None:
                L = cv2.resize(lay, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if abs(s - 1) > 0.01 else lay
                cx, cy = x + w_ / 2 + it.get('dx', 0) * s, y + h_ / 2 + it.get('dy', 0) * s
                px, py = int(round(cx - L.shape[1] / 2)), int(round(cy - L.shape[0] / 2))
                a0x, a0y, a1x, a1y = max(0, px), max(0, py), min(W, px + L.shape[1]), min(H, py + L.shape[0])
                if a1x > a0x and a1y > a0y: out[a0y:a1y, a0x:a1x] = L[a0y - py:a1y - py, a0x - px:a1x - px]
        else: track.append((f0 + i, round(best[0], 3) if best else 0))
        cv2.imwrite(os.path.join(d, f'{i:04d}.png'), out)
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sp))))
    pat = os.path.relpath(os.path.join(os.path.abspath(d), '%04d.png'), root)
    so['items'] = [x for x in so['items'] if x['pattern'] != pat]
    so['items'].append(dict(kind='seq', pattern=pat, n=f1 - f0, t0=round(f0 / FPS, 4), t1=round(f1 / FPS, 4)))
    json.dump(track, open(os.path.join(d, 'track.json'), 'w'))
    print(it['name'], lang, 'frames', f1 - f0, 'hits', hits)
json.dump(so, open(sp, 'w'), indent=1)
if mk is not None: json.dump({str(k): v for k, v in M.items()}, open(mk, 'w')); print('masks', mk, len(M))
