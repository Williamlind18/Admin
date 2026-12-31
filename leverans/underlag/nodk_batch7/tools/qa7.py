"""QA for one NO/DK batch 7 render: length vs the Swedish ad, black stretches, loudness, speech without a caption, and a
contact sheet of frames (opening, splice, a few body points, the end).  usage: qa7.py LANG KEY [T1,T2,...]"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7)
sys.path.insert(0, W7)
from cfg10 import ADS, PAR, timing
L, K = sys.argv[1], sys.argv[2]
f = f"out/{L}/{K}.mp4"


def probe(p, what="format=duration"):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", what, "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()


d, dsv = float(probe(f)), float(probe(f"sv/{K}.mp4"))
bd = subprocess.run(["ffmpeg", "-nostdin", "-i", f, "-vf", "blackdetect=d=0.25:pix_th=0.06", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
eb = subprocess.run(["ffmpeg", "-nostdin", "-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)[-1])
# speech without a caption
words = json.load(open(f"work/{L}/{K}/words_global.json"))
ev = []
for l in open(f"cap/{L}_{K}/final.ass", encoding="utf-8"):
    if l.startswith("Dialogue:"):
        p = l.split(",", 9)
        t = lambda z: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*z.split(":"))
        ev.append((t(p[1]), t(p[2])))
unc = 0.0
for w in words:
    a, b = w["start"], w["end"]
    cov = sum(max(0, min(b, e) - max(a, s)) for s, e in ev)
    unc += max(0, (b - a) - cov)
print(f"{L} {K}: {d:.2f}s (sv {dsv:.2f}), black {blacks or 'none'}, {I} LUFS, speech without caption {unc:.2f}s, "
      f"{os.path.getsize(f) / 2**20:.1f} MB")
if K == "CP":
    ts = [1.0, 60.0, 195.6, 327.5, 352.5, 355.0, 358.5, 362.5]
else:
    fps = PAR[ADS[K]["par"]]["fps"]; nV = int(round(timing(K)["Vo"] * fps))   # as b10_build (open_jobs.txt holds nV + 4 cleaned frames)
    sp = nV / fps
    ts = [0.5, sp * 0.6, sp - 0.05, sp + 0.1, sp + 2.0, d * 0.4, d * 0.7, d - 1.0]
if len(sys.argv) > 3: ts = [float(x) for x in sys.argv[3].split(",")]
ims = []
for t in ts:
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=270:-2", "-f", "image2pipe",
                        "-vcodec", "png", "-"], capture_output=True).stdout
    open("chk/_q.png", "wb").write(r); ims.append(Image.open("chk/_q.png").convert("RGB"))
w, h = ims[0].size
sheet = Image.new("RGB", (w * len(ims), h))
for i, im in enumerate(ims): sheet.paste(im, (i * w, 0))
sheet.save(f"chk/qa_{L}_{K}.jpg", quality=88)
print("  frames at", ", ".join(f"{t:.2f}" for t in ts), "->", f"chk/qa_{L}_{K}.jpg")
