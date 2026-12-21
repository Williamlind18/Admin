"""Per frame of sv/A5C5: mean abs diff between the frame and each Swedish overlay PNG inside its opaque area (half res).
writes det.json {name: [diff per frame]}"""
import json, subprocess, numpy as np
from PIL import Image
W, H = 360, 640
names = ["amy","pro","lip","nasa_a","nasa_b","nasa_c","nasa_d","nasa_low","sms1","sms2","card_prod","card_offer","card_years","bar_30","endcard33"]
refs = {}
for n in names:
    im = Image.open(f"sv/ov/{n}.png").convert("RGBA").resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32)
    m = a[:, :, 3] > 250
    if n.startswith("card") or n == "endcard33":
        m[170:430, 60:300] = False   # product image differs
        m[400:470, :] = False
    if n.startswith("sms"):
        m[395:430, 50:320] = False   # text differs between sms1/sms2 only a little; keep the bubble
    ys, xs = np.where(m)
    sel = np.arange(0, len(ys), 3)
    refs[n] = (ys[sel], xs[sel], a[ys[sel], xs[sel], :3])
pr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", "../sv/A5C5.mp4", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
out = {n: [] for n in names}
while True:
    b = pr.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    for n, (ys, xs, c) in refs.items():
        out[n].append(round(float(np.abs(f[ys, xs] - c).mean()), 1))
json.dump(out, open("det.json", "w"))
print("frames", len(out["amy"]))
