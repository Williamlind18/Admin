"""Replace frames START.. of BASE with the frames of SEG (same size/fps); write OUT (libx264 crf 14). usage: splice6.py BASE SEG START OUT [SEG2 START2 ...]"""
import json, subprocess, sys, numpy as np
base, out = sys.argv[1], sys.argv[-1]; pairs = sys.argv[2:-1]
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",base],capture_output=True,text=True).stdout)["streams"][0]
W, H, R = o["width"], o["height"], o["r_frame_rate"]
segs = []
for i in range(0, len(pairs), 2):
    segs.append((int(pairs[i + 1]), subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",pairs[i],"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)))
dec = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",base,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",R,"-i","-","-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
n = W * H * 3; f = 0; rep = 0
while True:
    b = dec.stdout.read(n)
    if len(b) < n: break
    for j, (st, p) in enumerate(segs):
        if p is not None and f >= st:
            s = p.stdout.read(n)
            if len(s) == n: b = s; rep += 1; break
            segs[j] = (st, None)
    enc.stdin.write(b); f += 1
enc.stdin.close(); enc.wait(); print(out, "frames", f, "replaced", rep)
