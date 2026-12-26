#!/usr/bin/env python3
"""b4 C2 base: Swedish footage everywhere, text-free (Vmake) only where the Swedish captions are (top band 0-9.6 s, bottom band
always), chosen per frame by the diff mask, dilated and feathered. Keeps the packaging text Vmake smeared elsewhere."""
import subprocess, numpy as np, cv2, sys
SV = "sv/B4C2.mp4"; TF = "/home/user/Admin/leverans/underlag/textfri_vinnare/textfri_b4-C2.mp4"; OUT = sys.argv[1]
W, H = 1080, 1920; FPS = "30000/1001"
def rd(p): return subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10**8)
a, b = rd(SV), rd(TF)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
bands_all = [(1290, 1450)]; band_top = (370, 610)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)); n = 0; fs = W * H * 3
while True:
    x = a.stdout.read(fs); y = b.stdout.read(fs)
    if len(x) < fs or len(y) < fs: break
    A = np.frombuffer(x, np.uint8).reshape(H, W, 3); B = np.frombuffer(y, np.uint8).reshape(H, W, 3)
    t = n * 1001 / 30000; m = np.zeros((H, W), np.uint8)
    bands = bands_all + ([band_top] if t < 9.7 else [])
    for r0, r1 in bands:
        d = np.abs(A[r0:r1].astype(np.int16) - B[r0:r1].astype(np.int16)).max(2) > 28
        m[r0:r1] = d.astype(np.uint8) * 255
    if m.any():
        m = cv2.dilate(m, k); m = cv2.GaussianBlur(m, (21, 21), 0).astype(np.float32)[..., None] / 255.0
        O = (A * (1 - m) + B * m).astype(np.uint8)
    else:
        O = A
    enc.stdin.write(O.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("frames", n)
