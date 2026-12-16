#!/usr/bin/env python3
"""Put our Sweden map shot (MAP.mp4, 76 frames) in place of the original's US map, frames 5433-5508 of VIDEO.
Usage: video70_splice_map.py VIDEO.mp4 MAP.mp4 OUT.mp4 [--crf 14]"""
import subprocess, sys, numpy as np
W, H, F0, F1 = 720, 1280, 5433, 5508
vid, mp, out = sys.argv[1:4]
crf = sys.argv[sys.argv.index("--crf") + 1] if "--crf" in sys.argv else "14"
n = W * H * 3
rd = lambda p: subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
v, m = rd(vid), rd(mp)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", crf, "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
f = used = 0
while True:
    b = v.stdout.read(n)
    if len(b) < n: break
    if F0 <= f <= F1:
        mb = m.stdout.read(n)
        assert len(mb) == n, f"map video too short at {f}"
        b = mb; used += 1
    enc.stdin.write(b); f += 1
enc.stdin.close(); enc.wait()
print("frames", f, "map frames", used)
