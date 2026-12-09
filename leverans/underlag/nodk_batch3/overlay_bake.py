#!/usr/bin/env python3
"""Bake overlays into a base video (frame-exact): relabel.py sequences (spec.json) and static PNGs.
usage: overlay_bake.py BASE.mp4 OUT.mp4 [--spec DIR/spec.json ...] [--png file.png:t0:t1 ...] [--fade 0.25]
Spec patterns are relative to the spec's grandparent's parent (the relabel working dir, e.g. ovl/no).
Static PNGs are full-frame RGBA (or RGB = opaque), shown for t0 <= t < t1, with an optional fade-in/out."""
import json, os, subprocess, sys
import numpy as np, cv2
base, out = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
specs = [args[i + 1] for i, a in enumerate(args) if a == "--spec"]
pngs = [args[i + 1] for i, a in enumerate(args) if a == "--png"]
fade = float(args[args.index("--fade") + 1]) if "--fade" in args else 0.0
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                               "-of", "json", base], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a) / float(b)
items = []
for sp in specs:
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sp))))  # ovl/<lang>
    for it in json.load(open(sp))["items"]:
        f0 = int(round(it["t0"] * fps))
        items.append(dict(kind="seq", f0=f0, f1=f0 + it["n"], pat=os.path.join(root, it["pattern"])))
for p in pngs:
    path, t0, t1 = p.rsplit(":", 2)
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    if im.shape[:2] != (H, W):
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    items.append(dict(kind="png", f0=int(round(float(t0) * fps)), f1=int(round(float(t1) * fps)), img=im))
dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", o["r_frame_rate"],
                        "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
n = W * H * 3; f = 0; used = 0
while True:
    buf = dec.stdout.read(n)
    if len(buf) < n:
        break
    img = None
    for it in items:
        if it["f0"] <= f < it["f1"]:
            if it["kind"] == "seq":
                ov = cv2.imread(it["pat"] % (f - it["f0"]), cv2.IMREAD_UNCHANGED)
                if ov is None:
                    continue
                if ov.ndim == 2:
                    ov = cv2.cvtColor(ov, cv2.COLOR_GRAY2BGR)
                if ov.shape[2] == 3:   # opaque full frames (prodseq.py)
                    ov = np.dstack([ov, np.full(ov.shape[:2], 255, np.uint8)])
                if ov.shape[:2] != (H, W):
                    ov = cv2.resize(ov, (W, H), interpolation=cv2.INTER_AREA)
                k = 1.0
            else:
                ov = it["img"]
                k = 1.0
                if fade > 0:
                    k = min(1.0, (f - it["f0"] + 1) / (fade * fps), (it["f1"] - f) / (fade * fps))
            if img is None:
                img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
            al = ov[..., 3:4].astype(np.float32) / 255.0 * k
            img = img * (1 - al) + ov[..., :3].astype(np.float32) * al
            used += 1
    enc.stdin.write(buf if img is None else img.clip(0, 255).astype(np.uint8).tobytes())
    f += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("baked", out, "frames", f, "overlay frames", used)
