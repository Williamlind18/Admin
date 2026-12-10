"""Event-level caption-bar boxes (union of source detections per SRT event, default box if none) and the frames of the
CLEAN video where a bar is still visible inside them.  usage: remnants2.py CLEAN SRC_BARS.json SRT OUT.json [--default x0,y0,x1,y1]"""
import json, re, subprocess, sys
import numpy as np
clean, barsp, srt, out = sys.argv[1:5]
dflt = [int(v) for v in sys.argv[sys.argv.index("--default") + 1].split(",")] if "--default" in sys.argv else [90, 585, 630, 690]
bars = {int(k): v for k, v in json.load(open(barsp)).items()}
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", clean], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a) / float(b)
def ts(s):
    h, m, r = s.split(":"); sec, ms = r.split(","); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
ev = [(int(ts(x) * fps) - 2, int(ts(y) * fps) + 2) for x, y in re.findall(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)", open(srt, encoding="utf-8").read())]
fbox = {}
for f0, f1 in ev:
    bs = [bx for f in range(f0, f1 + 1) for bx in bars.get(f, [])]
    if bs:   # cluster by centre y (captions can sit at two places in one event)
        groups = []
        for x0, y0, x1, y1 in bs:
            cy = (y0 + y1) / 2
            for g in groups:
                if abs(g["cy"] - cy) < 40: g["b"].append((x0, y0, x1, y1)); break
            else: groups.append(dict(cy=cy, b=[(x0, y0, x1, y1)]))
        boxes = [[min(v[0] for v in g["b"]) - 3, min(v[1] for v in g["b"]) - 3, max(v[2] for v in g["b"]) + 3, max(v[3] for v in g["b"]) + 3]
                 for g in groups if len(g["b"]) >= 3]
        if not boxes: boxes = [dflt]
    else:
        boxes = [dflt]
    for f in range(f0, f1 + 1): fbox.setdefault(f, []).extend(boxes)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", clean, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
hit = set(); n = 0
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    if n in fbox:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        for x0, y0, x1, y1 in fbox[n]:
            r = f[max(0, y0 + 8):min(H, y1 - 8), max(0, x0 + 8):min(W, x1 - 8)]
            if not r.size: continue
            wf = (r.min(axis=2) > 245).mean(); df = (r.max(axis=2) < 60).mean()
            if wf > 0.25 or (wf > 0.08 and df > 0.02): hit.add(n)
    n += 1
full = {}
for k in hit:
    for j in range(k - 3, k + 4):
        if j in fbox: full[str(j)] = fbox[j]
json.dump(full, open(out, "w"))
print("remnants2", len(hit), "frames with visible bars ->", len(full), "frames to redo")
