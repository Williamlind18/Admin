"""Caption pills at known heights: in each cue frame, for each height YC (+-24 px), find a centred run of near-white
columns in a 26-px band with dark text inside.  usage: pillrow5.py KEY OUT.json --ycs 240,470,640,850 [--src V] [--t1 S] [--skip a-b]"""
import json, re, subprocess, sys, numpy as np, cv2
k, out = sys.argv[1], sys.argv[2]
def opt(n, d): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
YCS = [int(v) for v in opt('--ycs', '640,850').split(',')]; src = opt('--src', f'sv/{k}.mp4'); t1 = float(opt('--t1', 1e9))
SK = [int(v) for v in opt('--skip', '0-0').split('-')]
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
on = set()
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', L[1]); g = [int(x) for x in m.groups()]
    a_, b_ = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
    if a_ < t1:
        for f in range(int(a_ * fps) - 3, int(min(b_, t1) * fps) + 4): on.add(f)
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
M = {}; i = 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    if i in on and not (SK[0] <= i < SK[1]):
        g = np.frombuffer(b, np.uint8).reshape(H, W).astype(int); best = None
        for yc in YCS:
            for y in range(yc - 24, yc + 25, 2):
                band = g[y - 13:y + 13]
                wcol = (band >= 238).mean(0)               # white columns (the pill box, between letters)
                dcol = (band < 90).any(0)                  # columns with dark text
                cand = (wcol > 0.55) | (dcol & ((band >= 238).mean(0) > 0.25))
                cand = np.convolve(cand.astype(float), np.ones(9), 'same') > 4
                xs = np.where(cand)[0]
                if not len(xs): continue
                gaps = np.where(np.diff(xs) > 1)[0]; st_ = np.r_[xs[0], xs[gaps + 1]]; en_ = np.r_[xs[gaps], xs[-1]]
                j = [q for q in range(len(st_)) if st_[q] - 30 <= W / 2 <= en_[q] + 30]
                if not j: continue
                x0, x1 = st_[j[0]], en_[j[0]]
                if not (50 <= x1 - x0 <= 600) or abs((x0 + x1) / 2 - W / 2) > 60: continue
                ink = (band[4:-4, x0:x1] < 90).mean()
                if not (0.03 <= ink <= 0.4): continue
                white = (band[:, x0:x1] >= 238).mean()
                score = white + 0.5 * min(ink, 0.15)
                if white > 0.45 and (best is None or score > best[0]): best = (score, x0, x1, y)
        if best:
            _, x0, x1, y = best
            M[str(i)] = [[int(max(0, x0 - 10)), int(max(0, y - 24)), int(min(W, x1 + 10)), int(min(H, y + 24))]]
    i += 1
json.dump(M, open(out, 'w')); print(k, 'cue frames', len(on), 'pills', len(M))
