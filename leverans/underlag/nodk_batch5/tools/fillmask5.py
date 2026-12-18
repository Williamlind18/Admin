"""Fill caption-mask gaps inside cue times: a cue frame without a box gets the nearest box within 6 frames,
else the cue's widest box. usage: fillmask5.py KEY MASKS.json [--t1 SEC] [--t0 SEC]"""
import json, re, sys
k, p = sys.argv[1], sys.argv[2]
def opt(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
t1, t0 = opt('--t1', 1e9), opt('--t0', 0)
import subprocess
fps = eval(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', f'sv/{k}.mp4'], capture_output=True, text=True).stdout.strip())
M = {int(a): b for a, b in json.load(open(p)).items()}; add = 0
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', L[1]); g = [int(x) for x in m.groups()]
    a_, b_ = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
    if a_ >= t1 or b_ <= t0: continue
    fr = range(int(max(a_, t0) * fps) - 2, int(min(b_, t1) * fps) + 3)
    have = [f for f in fr if f in M]
    wid = max((M[f][0] for f in have), key=lambda r: r[2] - r[0]) if have else None
    for f in fr:
        if f in M: continue
        near = [h for h in have if abs(h - f) <= 6]
        if near: M[f] = M[min(near, key=lambda h: abs(h - f))]; add += 1
        elif wid: M[f] = [wid]; add += 1
json.dump({str(a): b for a, b in sorted(M.items())}, open(p, 'w'))
print(k, 'filled', add, 'total', len(M))
