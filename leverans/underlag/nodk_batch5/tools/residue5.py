"""Find caption remnants in a cleaned video: white text with a dark outline, or white boxes, in the caption rows,
inside the Swedish .srt cue times (+-3 frames).  usage: residue5.py KEY VIDEO OUT.json ROWS [--t1 SEC]
ROWS = "y0-y1[,y0-y1...]" in pixels. Writes {frame: [[x0,y0,x1,y1], ...]} (padded 10 px)."""
import json, re, subprocess, sys, numpy as np, cv2
k, src, out, rows = sys.argv[1], sys.argv[2], sys.argv[3], [tuple(map(int, r.split('-'))) for r in sys.argv[4].split(',')]
t1 = float(sys.argv[sys.argv.index('--t1') + 1]) if '--t1' in sys.argv else 1e9
MK = {int(a): b for a, b in json.load(open(sys.argv[sys.argv.index('--mask') + 1])).items()} if '--mask' in sys.argv else None
NEAR = int(sys.argv[sys.argv.index('--near') + 1]) if '--near' in sys.argv else 80
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
on = set()
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', L[1]); g = [int(x) for x in m.groups()]
    a_, b_ = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
    if a_ >= t1: continue
    for f in range(int(a_ * fps) - 3, int(min(b_, t1) * fps) + 4): on.add(f)
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
M = {}; i = 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    if i in on:
        g = np.frombuffer(b, np.uint8).reshape(H, W)
        R = []
        for y0, y1 in rows:
            s = g[y0:y1]
            txt = (s > 225) & (cv2.dilate((s < 60).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)    # outlined text
            box = (s > 242)
            cnt = txt.sum(0)
            col = np.convolve((cnt > 1).astype(float), np.ones(15), 'same') > 0
            bx = np.convolve((box.mean(0) > 0.45).astype(float), np.ones(5), 'same') > 0
            for c in (col, bx):
                xs = np.where(c)[0]
                if not len(xs): continue
                gaps = np.where(np.diff(xs) > 1)[0]; st_ = np.r_[xs[0], xs[gaps + 1]]; en_ = np.r_[xs[gaps], xs[-1]]
                for a_, e_ in zip(st_, en_):
                    if e_ - a_ < 14: continue
                    if c is col and txt[:, a_:e_ + 1].sum() < 40: continue
                    if MK is not None:
                        ms = [q for q in MK.get(i, []) if q[1] < y1 and q[3] > y0]
                        if not ms or not any(a_ < q[2] + NEAR and e_ > q[0] - NEAR for q in ms): continue
                    R.append([int(max(0, a_ - 10)), y0, int(min(W, e_ + 10)), y1])
        if R: M[str(i)] = R
    i += 1
json.dump(M, open(out, 'w')); print(k, 'frames with remnants', len(M))
