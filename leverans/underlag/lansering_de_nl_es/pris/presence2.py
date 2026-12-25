"""presence2.py KEY BASE T0 T1 x0,y0,x1,y1: frames where the Swedish differs from the base inside the ROI (diff>45 share)."""
import sys, subprocess, numpy as np, json
k, base, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); x0, y0, x1, y1 = map(int, sys.argv[5].split(","))
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",f"sv/{k}.mp4"],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; n = int(round((t1 - t0) * 30))
def fr(p):
    b = subprocess.run(["ffmpeg","-v","error","-ss",f"{t0:.4f}","-i",p,"-frames:v",str(n),"-vf",f"crop={x1-x0}:{y1-y0}:{x0}:{y0}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, y1 - y0, x1 - x0).astype(int)
S, B = fr(f"sv/{k}.mp4"), fr(base); on = None; runs = []
for i in range(min(len(S), len(B))):
    v = (np.abs(S[i] - B[i]) > 45).mean() > 0.03
    if v and on is None: on = i
    if not v and on is not None: runs.append((on, i)); on = None
if on is not None: runs.append((on, min(len(S), len(B))))
print([(round(t0 + a / 30, 3), round(t0 + b / 30, 3)) for a, b in runs if b - a > 2])
