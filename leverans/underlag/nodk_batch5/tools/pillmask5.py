"""Per-frame masks for white caption pills (black text in a pure-white rounded box) at any height, only inside the
.srt cue times (+-3 frames).  usage: pillmask5.py KEY OUT.json [--pad 6] [--t1 SEC] [--hmin 22 --hmax 60]"""
import json, re, subprocess, sys, numpy as np, cv2
k, out = sys.argv[1], sys.argv[2]
def opt(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
pad, t1, hmin, hmax = int(opt('--pad', 6)), opt('--t1', 1e9), opt('--hmin', 22), opt('--hmax', 60)
YCS = [int(v) for v in sys.argv[sys.argv.index('--ycs') + 1].split(',')] if '--ycs' in sys.argv else []
NOFB = [int(v) for v in sys.argv[sys.argv.index('--nofb') + 1].split('-')] if '--nofb' in sys.argv else [0, 0]
src = sys.argv[sys.argv.index('--src') + 1] if '--src' in sys.argv else f'sv/{k}.mp4'
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
on = set()
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', L[1]); g = [int(x) for x in m.groups()]
    a_, b_ = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
    if a_ >= t1: continue
    for f in range(int(a_ * fps) - 3, int(min(b_, t1) * fps) + 4): on.add(f)
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
M = {}; i = 0; lasty = None
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in on:
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3); hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        wm = ((hsv[..., 2] >= 243) & (hsv[..., 1] <= 16)).astype(np.uint8)
        wm = cv2.morphologyEx(wm, cv2.MORPH_CLOSE, np.ones((7, 15), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(wm); R = []
        for j in range(1, n):
            x, y, w, h, a = st[j]
            if not (hmin <= h <= hmax and 50 <= w <= 560 and w > 2.2 * h): continue
            if abs(x + w / 2 - W / 2) > 140: continue
            if a < 0.75 * w * h: continue                       # a filled box, not a white object outline
            ink = (g[y + 3:y + h - 3, x + 4:x + w - 4] < 90).mean()
            if not (0.04 <= ink <= 0.45): continue
            R.append([int(max(0, x - pad)), int(max(0, y - pad)), int(min(W, x + w + pad)), int(min(H, y + h + pad))])
        if R:   # white fragments on the same row (leftovers of a wider original pill) go in the mask too
            yc_ = (R[0][1] + R[0][3]) / 2
            for j in range(1, n):
                x, y, w, h, a = st[j]
                if abs(y + h / 2 - yc_) < 8 and hmin * 0.6 <= h <= hmax and w >= 12 and a > 0.6 * w * h:
                    r_ = [int(max(0, x - pad)), int(max(0, y - pad)), int(min(W, x + w + pad)), int(min(H, y + h + pad))]
                    if all(abs(r_[0] - q[0]) > 4 or abs(r_[2] - q[2]) > 4 for q in R): R.append(r_)
            M[str(i)] = R; lasty = yc_
        elif not (NOFB[0] <= i < NOFB[1]):   # pill merged into a white background: find its dark text near a known pill height
          best = None
          for yc in ([int(lasty)] if lasty is not None else []) + YCS:
            y0, y1 = max(0, yc - 40), min(H, yc + 40)
            ink = (g[y0:y1, :] < 80)
            for r0 in range(0, y1 - y0 - 12, 2):          # a 14-px text row with dark letters, centred columns
                band = ink[r0:r0 + 14]
                col = np.convolve(band.any(0).astype(float), np.ones(25), 'same') > 0
                xs = np.where(col)[0]
                if not len(xs): continue
                gaps = np.where(np.diff(xs) > 1)[0]; st_ = np.r_[xs[0], xs[gaps + 1]]; en_ = np.r_[xs[gaps], xs[-1]]
                j = [q for q in range(len(st_)) if st_[q] <= W / 2 <= en_[q]]
                if not j: continue
                x0_, x1_ = st_[j[0]], en_[j[0]]
                if not (40 < x1_ - x0_ < 470): continue
                dens = band[:, x0_:x1_].mean()
                score = dens - 0.002 * abs(r0 + 7 + y0 - yc)
                if best is None or score > best[0]: best = (score, x0_, x1_, r0 + y0)
          if best and best[0] > 0.06:
            _, x0_, x1_, ty = best
            M[str(i)] = [[int(max(0, x0_ - 4 - pad)), int(max(0, ty - 12 - pad)), int(min(W, x1_ + 4 + pad)), int(min(H, ty + 26 + pad))]]
    i += 1
json.dump(M, open(out, 'w')); print(k, 'frames', i, 'cue frames', len(on), 'masked', len(M))
