"""Per-frame masks for our own burned-in Swedish captions, only inside the .srt cue times (+-3 frames).
Rows are fixed (caption centre YC +- HH px); columns: the text cluster around the centre line.
mode outline: white text with a dark outline; mode pill: the white caption box.
usage: capmask5.py KEY MODE YC_FRAC HH OUT.json [--t1 SEC] [--t0 SEC] [--cx 360]"""
import json, re, subprocess, sys, numpy as np, cv2
k, mode, ycf, HH, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
def opt(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
t1, t0 = opt('--t1', 1e9), opt('--t0', 0)
src = f'sv/{k}.mp4'
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate']); CX = int(opt('--cx', W / 2))
cues = []
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', L[1]); g = [int(x) for x in m.groups()]
    cues.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000))
on = set()
for a, b in cues:
    if a >= t1 or b <= t0: continue
    for f in range(int(max(a, t0) * fps) - 3, int(min(b, t1) * fps) + 4): on.add(f)
YC = int(ycf * H); Y0, Y1 = YC - HH, YC + HH
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-vf', f'crop={W}:{Y1 - Y0}:0:{Y0}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
M = {}; i = 0; n = W * (Y1 - Y0)
while True:
    b = p.stdout.read(n)
    if len(b) < n: break
    if i in on:
        g = np.frombuffer(b, np.uint8).reshape(Y1 - Y0, W)
        if mode == 'outline':
            hit = ((g > 225) & (cv2.dilate((g < 60).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)).sum(0)
        else:
            hit = ((g > 240).sum(0) > (Y1 - Y0) * 0.35).astype(int) * 3
        col = np.convolve((hit > 1).astype(float), np.ones(31), 'same') > 0
        # cluster containing the centre (or nearest to it)
        xs = np.where(col)[0]
        if len(xs):
            gaps = np.where(np.diff(xs) > 1)[0]; starts = np.r_[xs[0], xs[gaps + 1]]; ends = np.r_[xs[gaps], xs[-1]]
            j = int(np.argmin([0 if s <= CX <= e else min(abs(s - CX), abs(e - CX)) for s, e in zip(starts, ends)]))
            s, e = starts[j], ends[j]
            if e - s > 20 and (s <= CX <= e or min(abs(s - CX), abs(e - CX)) < 80):
                M[str(i)] = [[int(max(0, s - 8)), Y0, int(min(W, e + 8)), Y1]]
    i += 1
json.dump(M, open(out, 'w'))
print(k, mode, 'frames', i, 'cue frames', len(on), 'masked', len(M), 'rows', Y0, Y1)
