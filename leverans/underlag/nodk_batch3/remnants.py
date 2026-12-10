"""Frames where a caption bar found in the SOURCE (capbars.py json) is still visible in the CLEAN video.
usage: remnants.py CLEAN SRC_BARS.json OUT.json [--frac 0.25]"""
import json, subprocess, sys
import numpy as np
clean, barsp, out = sys.argv[1], sys.argv[2], sys.argv[3]
frac = float(sys.argv[sys.argv.index("--frac") + 1]) if "--frac" in sys.argv else 0.25
bars = {int(k): v for k, v in json.load(open(barsp)).items()}
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", clean], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", clean, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
res = {}; n = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if n in bars:
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        keep = []
        for x0, y0, x1, y1 in bars[n]:
            r = f[max(0, y0 + 6):y1 - 6, max(0, x0 + 6):x1 - 6]
            if r.size and (r.min(axis=2) > 245).mean() > frac: keep.append([x0 - 3, y0 - 3, x1 + 3, y1 + 3])
        if keep: res[n] = keep
    n += 1
# widen each hit to +-3 frames with the source boxes
full = {}
for k in res:
    for j in range(k - 3, k + 4):
        if j in bars: full[str(j)] = [[x0 - 3, y0 - 3, x1 + 3, y1 + 3] for x0, y0, x1, y1 in bars[j]]
json.dump(full, open(out, "w"))
print("remnants", len(res), "frames with visible bars ->", len(full), "frames to redo")
