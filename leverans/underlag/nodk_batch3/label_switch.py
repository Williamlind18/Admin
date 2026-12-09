"""Find the frames where the text inside a fixed label box changes.  usage: label_switch.py VIDEO T0 T1 x0,y0,x1,y1"""
import subprocess, sys, json, numpy as np
src, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); x0, y0, x1, y1 = map(int, sys.argv[4].split(","))
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a)/float(b)
f0 = int(round(t0*fps))
p = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",src,"-vf",f"select='between(n\\,{f0}\\,{int(t1*fps)})'","-vsync","0","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
fr = np.frombuffer(p, np.uint8).reshape(-1, H, W)[:, y0:y1, x0:x1]
ink = fr < 90; white = (fr > 225).mean((1, 2))
prev = None
for i, m in enumerate(ink):
    d = (m ^ prev).mean() / max(m.mean(), 1e-3) if prev is not None else 0
    flag = " <== switch" if d > 0.5 else ""
    print(f"f{f0+i:5d} t={(f0+i)/fps:7.3f} white={white[i]:.2f} ink={m.mean():.3f} change={d:.2f}{flag}")
    prev = m
