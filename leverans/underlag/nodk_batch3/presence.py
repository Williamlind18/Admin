"""Timeline of a white label inside ROI: prints spans where the inner rows of the ROI are mostly near-white.
usage: presence.py VIDEO x0,y0,x1,y1 [--thr 0.6] [--fps 10]"""
import json, subprocess, sys, numpy as np
src = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2].split(","))
thr = float(sys.argv[sys.argv.index("--thr") + 1]) if "--thr" in sys.argv else 0.6
FPS = float(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 30
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a)/float(b)
p = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",src,"-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
f = 0; on = []
while True:
    buf = p.stdout.read(W*H)
    if len(buf) < W*H: break
    g = np.frombuffer(buf, np.uint8).reshape(H, W)[y0:y1, x0:x1]
    rows = (g > 225).mean(1)
    # a label = several consecutive almost-white rows near top AND bottom of the roi, plus dark ink in the middle
    top = rows[: max(3, len(rows)//8)].mean(); bot = rows[-max(3, len(rows)//8):].mean(); ink = (g < 80).mean()
    on.append(top > thr and bot > thr and 0.01 < ink < 0.5)
    f += 1
spans = []; st = None
for i, v in enumerate(on + [False]):
    if v and st is None: st = i
    if not v and st is not None:
        if i - st >= 3: spans.append((st, i))
        st = None
for s, e in spans: print(f"frames {s}-{e-1}  t {s/fps:.3f}-{e/fps:.3f}")
