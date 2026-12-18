"""Swap every Swedish Maskinrent box (assets/box_sv.png, alpha) in frames A..B of sv/KEY.mp4 for the Nordvask box
(assets/box_no.png), per frame: masked multi-scale template match (up to MAXN boxes, back box pasted first).
Writes OUTDIR/<lang>/%04d.png (same box art for NO and DA, so one sequence serves both) and OUTDIR/matches.json.
usage: boxswap5.py KEY A_SEC B_SEC OUTDIR [--maxn 2]"""
import json, os, subprocess, sys, numpy as np, cv2
a = sys.argv[1:]; maxn = 2; CAPBAND = None; PAIR = '--pair' in a
if PAIR: a.remove('--pair')
if '--capband' in a: i = a.index('--capband'); CAPBAND = tuple(float(v) for v in a[i + 1].split(',')); del a[i:i + 2]
if '--maxn' in a: i = a.index('--maxn'); maxn = int(a[i + 1]); del a[i:i + 2]
KEY, A, B, OD = a[0], float(a[1]), a[2], a[3]
src = f'sv/{KEY}.mp4'
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-show_entries', 'format=duration', '-of', 'json', src], capture_output=True, text=True).stdout)
W, H = o['streams'][0]['width'], o['streams'][0]['height']; fps = eval(o['streams'][0]['r_frame_rate']); dur = float(o['format']['duration'])
B = dur if B == 'end' else float(B)
f0, f1 = int(round(A * fps)), int(round(B * fps))
raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{(f0 + 0.01) / fps:.4f}', '-i', src, '-frames:v', str(f1 - f0), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
bs = cv2.imread('assets/box_sv.png', cv2.IMREAD_UNCHANGED); bn = cv2.imread('assets/box_no.png', cv2.IMREAD_UNCHANGED)
bh, bw = bs.shape[:2]
D = 0.5  # matching resolution
def match(fr, scales):
    g = cv2.resize(fr, (int(W * D), int(H * D)), interpolation=cv2.INTER_AREA); res = []
    for s in scales:
        w, h = int(bw * s * D), int(bh * s * D)
        if w < 20 or h < 20 or w >= g.shape[1] * 1.6 or h >= g.shape[0]: continue
        t = cv2.resize(bs[:, :, :3], (w, h), interpolation=cv2.INTER_AREA); m = cv2.resize(bs[:, :, 3], (w, h))
        # allow boxes cropped at the frame edge: pad the frame
        P = max(w, h) // 2
        gp = cv2.copyMakeBorder(g, P, P, P, P, cv2.BORDER_CONSTANT, value=0)
        r = cv2.matchTemplate(gp, t, cv2.TM_CCORR_NORMED, mask=cv2.merge([m, m, m]))
        res.append((s, r, P, w, h))
    return res
def peaks(res, n):
    out = []
    for s, r, P, w, h in res:
        rr = r.copy()
        for _ in range(n):
            _, mv, _, (x, y) = cv2.minMaxLoc(rr)
            out.append((mv, s, (x - P) / D, (y - P) / D))
            cv2.rectangle(rr, (x - w // 2, y - h // 2), (x + w // 2, y + h // 2), 0, -1)
    out.sort(key=lambda z: -z[0]); keep = []
    for m in out:
        if all(abs(m[2] - k[2]) > bw * m[1] * 0.35 or abs(m[3] - k[3]) > bh * m[1] * 0.35 for k in keep): keep.append(m)
        if len(keep) == n: break
    return keep
def paste(img, s, x, y):
    w, h = int(round(bw * s)), int(round(bh * s)); p = cv2.resize(bn, (w, h), interpolation=cv2.INTER_CUBIC)
    x, y = int(round(x)), int(round(y)); x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    pp = p[y0 - y:y1 - y, x0 - x:x1 - x]; al = pp[:, :, 3:4] / 255.0
    img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + pp[:, :, :3] * al).astype(np.uint8)
os.makedirs(f'{OD}/no', exist_ok=True); os.makedirs(f'{OD}/da', exist_ok=True)
prev = None; log = []; HPREV = None
SIFT = cv2.SIFT_create(4000)
_big = cv2.resize(bs, (bw * 2, bh * 2), interpolation=cv2.INTER_CUBIC)
K1, D1 = SIFT.detectAndCompute(cv2.cvtColor(_big[:, :, :3], cv2.COLOR_BGR2GRAY), (_big[:, :, 3] > 128).astype(np.uint8))
for i, fr in enumerate(frames):
    if prev is None or i % 15 == 0:
        sc = np.arange(0.4, 3.2, 0.04)
    else:
        sc = sorted({round(p[1] + d, 3) for p in prev for d in np.arange(-0.03, 0.031, 0.01)})
    ms = peaks(match(fr, sc), 1)
    if not PAIR: ms = [m for m in ms if m[0] > 0.8] or ms[:1]
    HB = None
    if PAIR:   # a second, partly hidden box behind the front one, in perspective: SIFT homography on its visible part
        mv0, s0, x0f, y0f = ms[0]
        fm = np.ones((H, W), np.uint8); fm[max(0, int(y0f)):int(y0f + bh * s0), max(0, int(x0f)):int(x0f + bw * s0)] = 0
        k2, d2 = SIFT.detectAndCompute(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), fm)
        if d2 is not None and len(k2) > 10:
            mm = [x for x, y in cv2.BFMatcher().knnMatch(D1, d2, k=2) if x.distance < 0.75 * y.distance]
            if len(mm) > 20:
                sp = np.float32([K1[g.queryIdx].pt for g in mm]) / 2; dp = np.float32([k2[g.trainIdx].pt for g in mm])
                HB, inl = cv2.findHomography(sp, dp, cv2.RANSAC, 3.0)
                if inl is None or inl.sum() < 25: HB = None
        if HB is None and HPREV is not None: HB = HPREV
        HPREV = HB
    if prev is not None and i % 15 != 0 and len(ms) < len(prev): ms = prev
    prev = ms
    img = fr.copy()
    if CAPBAND:   # remove the burned-in Swedish caption (white text, dark outline) on the card's plain background
        y0, y1 = int(CAPBAND[0] * H), int(CAPBAND[1] * H)
        g = cv2.cvtColor(img[y0:y1], cv2.COLOR_BGR2GRAY)
        dark = (g < 90).astype(np.uint8)
        near = cv2.dilate(dark, np.ones((9, 9), np.uint8))
        m = cv2.dilate(((dark > 0) | ((g > 225) & (near > 0))).astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
        band = img[y0:y1].copy(); img[y0:y1] = cv2.inpaint(band, m, 6, cv2.INPAINT_TELEA)
    if PAIR and HB is not None:
        wp = cv2.warpPerspective(bn, HB, (W, H), flags=cv2.INTER_CUBIC); al = wp[:, :, 3:4] / 255.0
        img = (img * (1 - al) + wp[:, :, :3] * al).astype(np.uint8)
    for mv, s, x, y in sorted(ms, key=lambda z: z[0]):  # lower score (occluded back box) first
        paste(img, s, x, y)
    cv2.imwrite(f'{OD}/no/{i:04d}.png', img)
    log.append([[round(m[0], 3), round(m[1], 3), round(m[2], 1), round(m[3], 1)] for m in ms])
for i in range(len(frames)):
    if not os.path.exists(f'{OD}/da/{i:04d}.png'): os.symlink(os.path.abspath(f'{OD}/no/{i:04d}.png'), f'{OD}/da/{i:04d}.png')
json.dump({'key': KEY, 'a': f0 / fps, 'b': f1 / fps, 'n': len(frames), 'matches': log}, open(f'{OD}/matches.json', 'w'))
print(KEY, A, B, 'frames', len(frames), 'first', log[0], 'last', log[-1])
