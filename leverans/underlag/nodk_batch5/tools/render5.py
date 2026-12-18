#!/usr/bin/env python3
"""Rebuild a Swedish batch-6/7 ad's picture without Swedish text, frame by frame from clean sources (map/KEY.json),
with NO/DA cards and pills in place of the Swedish ones.
usage: render5.py KEY LANG [--plan-only]   (batch 5: card spans from cards5.json, any fps)   -> clean/KEY_LANG.mp4 and clean/KEY_plan.json
Card logic:
  b6 (KEY has b6c): last-quarter card runs: first run = c1|c5|c2 split at its two biggest cuts, last run (to the end) = c4.
       pill_30 where the Swedish shows the top pill, pill_order where it shows the bottom pill.
  b7c1: every card run = the Swedish product cards; runs that look like the box photo get c5, the rest c1.
Patches: patch/<srcbase>_<frame>.png replace single source frames (e.g. video22 frames with English text, LaMa-cleaned)."""
import json, os, subprocess, sys
import numpy as np, cv2
W0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(W0)
KEY, LANG = sys.argv[1], sys.argv[2]; PLAN_ONLY = '--plan-only' in sys.argv
LANGS = ['no', 'da'] if LANG == 'both' else [LANG]
M = json.load(open(f'map/{KEY}.json'))
si, fr, dist, cut = (np.array(M[k]) for k in ('src_idx', 'frame', 'dist', 'cut'))
N = len(si); SRCS = M['srcs']
def probe(p, what):
    return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', f'stream={what}', '-of', 'csv=p=0', p],
                          capture_output=True, text=True).stdout.strip()
W, H = (int(x) for x in probe(f'sv/{KEY}.mp4', 'width,height').split(','))
FMT = 'c916' if H == 1280 else 'c45'
FPSV = probe(f'sv/{KEY}.mp4', 'r_frame_rate'); FPSF = eval(FPSV)
CDS = {l: f'cards/{l}/{FMT}/' for l in LANGS}
FPS = {i: eval(probe(p, 'r_frame_rate')) for i, p in enumerate(SRCS)}
THR = 28
card = dist > THR
def runs(mask):
    out, k = [], 0
    while k < N:
        if mask[k]:
            m = k
            while m < N and mask[m]: m += 1
            out.append([k, m]); k = m
        else: k += 1
    return out
crun = [r for r in runs(card) if r[1] - r[0] >= 8]
sv_cache = {}
def sv_frame(k):
    if k not in sv_cache:
        b = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{(k + 0.5) / FPSF:.4f}', '-i', f'sv/{KEY}.mp4', '-frames:v', '1',
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        sv_cache[k] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    return sv_cache[k]
items = []
cardspans = []   # (a, b, spec) spec: {'png': {lang: path}} or {'seq': {lang: dir}}
CFG = json.load(open('cards5.json')).get(KEY, [])
for c in CFG:
    ca = int(round(c['a'] * FPSF)); cb = N if c['b'] == 'end' else int(round(c['b'] * FPSF))
    cardspans.append((ca, min(cb, N), c))
cardspans.sort(key=lambda x: x[0])
iscard = np.zeros(N, bool)
for a, b, _ in cardspans: iscard[a:b] = True
# frames with high distance that are not cards -> take the mapping from neighbouring frames (offset continuation)
bad = card & ~iscard
# clip segments
MASK = (0.62, 0.88) if H == 1280 else (0.62, 0.88)
def thumbs(p):
    b = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-vf', 'scale=24:42:flags=area,format=gray', '-vsync', '0', '-f', 'rawvideo', '-'],
                       capture_output=True).stdout
    t = np.frombuffer(b, np.uint8).reshape(-1, 42, 24).astype(np.float32).copy(); t[:, int(MASK[0] * 42):int(MASK[1] * 42)] = 0; return t
SVT = thumbs(f'sv/{KEY}.mp4')
SRCT = []
for p in SRCS:
    t = np.load(f'map/thumbs_{os.path.basename(p)}.npy').copy(); t[:, int(MASK[0] * 42):int(MASK[1] * 42)] = 0; SRCT.append(t)
segs, k = [], 0
while k < N:
    if iscard[k]: k += 1; continue
    m = k + 1
    while m < N and not iscard[m] and si[m] == si[k] and (bad[m] or bad[m - 1] or abs(int(fr[m]) - int(fr[m - 1]) - 1) <= 4) and cut[m] < 30:
        m += 1
    segs.append([k, m]); k = m
plan = []
for a, b in segs:
    ks = np.arange(a, b); good = ~bad[a:b]; f = fr[a:b].astype(float)
    if good.sum() >= 6:
        kg, fg = ks[good], f[good]
        idx = np.linspace(0, len(kg) - 1, min(len(kg), 60)).astype(int)
        sl = [(fg[j] - fg[i]) / (kg[j] - kg[i]) for i in idx for j in idx if kg[j] - kg[i] >= 3]
        slope = float(np.clip(np.median(sl), 0, 3)) if sl else 1.0
        icpt = float(np.median(fg - slope * kg))
        pred = np.round(icpt + slope * ks).astype(int)
        res = np.median(np.abs(pred[good] - fg))
        if res > 3: pred = np.where(good, f, pred).astype(int)
    elif good.any():
        o = np.median((f - ks)[good]); pred = np.round(ks + o).astype(int)
    else:   # all bad: continue the previous segment's offset
        prev = plan[-1] if plan else None
        o = (prev['f'][-1] - (prev['b'] - 1)) if prev else 0
        pred = ks + o
    pred = np.clip(pred, 0, M['n_src'][si[a]] - 1)
    # keep the fit unless the raw nearest frame matches the Swedish frame clearly better (cut boundaries, stutters)
    T = SRCT[si[a]]
    dp = np.sqrt(((T[pred].reshape(len(pred), -1) - SVT[a:b].reshape(len(pred), -1)) ** 2).mean(1))
    use_raw = (~bad[a:b]) & (pred != fr[a:b]) & (dp > dist[a:b] + 2)
    pred = np.where(use_raw, fr[a:b], pred)
    nraw = int(use_raw.sum())
    if nraw: print(f'  raw frames used {a/30:.2f}-{b/30:.2f}: {nraw}')
    plan.append({'a': int(a), 'b': int(b), 'src': int(si[a]), 'f': [int(x) for x in pred]})
pill30 = np.zeros(N, bool); pillord = np.zeros(N, bool); POY = None
json.dump({'cardspans': [[a, b, 'card'] for a, b, _ in cardspans], 'segs': [[p['a'], p['b'], p['src'], p['f'][0], p['f'][-1]] for p in plan], 'full': [[p['src'], p['f']] for p in plan], 'srcs': SRCS, 'POY': POY,
           'pill30': runs(pill30), 'pillord': runs(pillord)}, open(f'clean/{KEY}_plan.json', 'w'))
print(KEY, 'segments', len(plan), 'cards', [(round(a / FPSF, 2), round(b / FPSF, 2)) for a, b, _ in cardspans])
if PLAN_ONLY: sys.exit()
def load_rgba(p): return cv2.imread(p, cv2.IMREAD_UNCHANGED)
def overlay(img, png, y):
    p = cv2.resize(png, (W, int(png.shape[0] * W / png.shape[1])), interpolation=cv2.INTER_AREA) if png.shape[1] != W else png
    h = p.shape[0]; y0, y1 = max(0, y), min(H, y + h); pp = p[y0 - y:y1 - y]
    a = pp[:, :, 3:4] / 255.0; img[y0:y1] = (img[y0:y1] * (1 - a) + pp[:, :, :3] * a).astype(np.uint8)

def card_frames(spec, lang, n):
    if 'seq' in spec:
        d = spec['seq'][lang]; out = []
        for i in range(n):
            im = cv2.imread(f'{d}/{i:04d}.png')
            if im is None: im = out[-1]
            out.append(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA) if im.shape[:2] != (H, W) else im)
        return out
    big = cv2.imread(spec['png'][lang]); big = cv2.resize(big, (W * 2, H * 2), interpolation=cv2.INTER_AREA)
    zm = spec.get('zoom', 0.0); out = []
    for i in range(n):
        z = 1 + zm * i / max(1, n); cw, ch = W * 2 / z, H * 2 / z; x0, y0 = (W * 2 - cw) / 2, (H * 2 - ch) / 2
        crop = big[int(round(y0)):int(round(y0 + ch)), int(round(x0)):int(round(x0 + cw))]
        out.append(cv2.resize(crop, (W, H), interpolation=cv2.INTER_AREA))
    return out
PTS = {}
def pts_table(src):
    if src not in PTS:
        cp = f"map/pts_{os.path.basename(SRCS[src])}.npy"
        if os.path.exists(cp): PTS[src] = np.load(cp)
        else:
            o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', SRCS[src]],
                               capture_output=True, text=True).stdout.split()
            PTS[src] = np.array([float(x.strip(',')) for x in o if x.strip(',')]); np.save(cp, PTS[src])
    return PTS[src]
RAWT = {}
def src_frames(src, f0, f1):
    """Decode source frames f0..f1 by frame index: seek a little early, then align on the map's thumbnails
    (ffmpeg seeking can land a frame off in some files)."""
    p = SRCS[src]; n = f1 - f0 + 1; T = pts_table(src); m = 8
    g0 = max(0, f0 - m); t0 = T[g0] - ((T[g0] - T[g0 - 1]) / 2 if g0 > 0 else 0)
    b = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{max(0, t0):.5f}', '-i', p, '-frames:v', str(n + 2 * m),
                        '-fps_mode', 'passthrough', '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       capture_output=True).stdout
    a = np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)
    if src not in RAWT: RAWT[src] = np.load(f'map/thumbs_{os.path.basename(SRCS[src])}.npy')
    ref = RAWT[src][f0:f1 + 1]
    th = np.array([cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (24, 42), interpolation=cv2.INTER_AREA) for x in a]).astype(np.float32)
    best = None
    for o in range(0, max(1, len(a) - n + 1)):
        k = min(n, len(a) - o); d = np.abs(th[o:o + k] - ref[:k]).mean()
        if best is None or d < best[0]: best = (d, o)
    o = best[1]; a = a[o:o + n]
    if len(a) < n: a = np.concatenate([a, np.repeat(a[-1:], n - len(a), 0)])
    return a
os.makedirs('clean', exist_ok=True)
encs = {l: subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', FPSV, '-i', '-',
                        '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'clean/{KEY}_{l}.mp4'], stdin=subprocess.PIPE) for l in LANGS}
events = sorted([(a, 'card', (a, b, sp)) for a, b, sp in cardspans] + [(p['a'], 'clip', p) for p in plan], key=lambda e: e[0])
written = 0; npatch = 0
for a, kind, x in events:
    assert a == written, (a, written)
    if kind == 'card':
        a, b, sp = x
        for l in LANGS:
            for img in card_frames(sp, l, b - a):
                encs[l].stdin.write(img.tobytes())
        written = b
    else:
        p = x; f = p['f']; base = os.path.splitext(os.path.basename(SRCS[p['src']]))[0]
        arr = src_frames(p['src'], min(f), max(f))
        for i, ff in enumerate(f):
            k = p['a'] + i
            pp = f'patch/{base}_{ff}.png'
            img0 = cv2.resize(cv2.imread(pp), (W, H)) if os.path.exists(pp) else arr[ff - min(f)]
            npatch += os.path.exists(pp)
            for l in LANGS:
                img = img0.copy()
                encs[l].stdin.write(img.tobytes())
        written = p['b']
for e in encs.values(): e.stdin.close(); e.wait()
print(KEY, LANGS, 'written', written, 'of', N, '| patched frames', npatch)
