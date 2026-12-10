"""Find leftover white caption bars (white rounded rectangle with black text, any position) during SRT events.
usage: capbars.py VIDEO SRT OUT.json [--hmin 50 --hmax 90 --wmin 120 --wmax 680]  -> {frame: [[x0,y0,x1,y1]]} (lama_fast format)"""
import json, re, subprocess, sys
import numpy as np
from scipy import ndimage as ndi
src, srt, out = sys.argv[1], sys.argv[2], sys.argv[3]
def opt(k, d): return int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
HMIN, HMAX, WMIN, WMAX = opt("--hmin", 50), opt("--hmax", 100), opt("--wmin", 120), opt("--wmax", 700); TH = opt("--th", 245)
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", src], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a) / float(b)
def ts(s):
    h, m, r = s.split(":"); sec, ms = r.split(","); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
ev = [(ts(x), ts(y)) for x, y in re.findall(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)", open(srt, encoding="utf-8").read())]
on = set()
for t0, t1 in ev:
    for f in range(int(t0 * fps) - 2, int(t1 * fps) + 3): on.add(f)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
res = {}; n = 0
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    if n in on:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        white = f.min(axis=2) > TH
        lab, k = ndi.label(white)
        boxes = []
        for i, sl in enumerate(ndi.find_objects(lab)):
            h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
            if not (HMIN <= h <= HMAX and WMIN <= w <= WMAX): continue
            comp = lab[sl] == i + 1
            filled = ndi.binary_fill_holes(comp)
            if filled.mean() < 0.85: continue           # rectangular
            inner = filled & ~comp
            dark = (f[sl].max(axis=2) < 110) & filled
            if dark.mean() < 0.015 or inner.mean() < 0.01: continue   # has text
            boxes.append([int(sl[1].start) - 5, int(sl[0].start) - 5, int(sl[1].stop) + 5, int(sl[0].stop) + 5])
        if boxes: res[str(n)] = boxes
    n += 1
json.dump(res, open(out, "w"))
print("capbars", out, len(res), "frames with bars of", n)
