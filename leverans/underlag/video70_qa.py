"""QA for caption removal: OCR the caption band of a cleaned video at N fps and flag frames whose text matches the
original English captions (>= 2 caption words of 3+ letters, or one of 6+). Usage: video70_qa.py VIDEO [--fps 4] [--t0 --t1]"""
import argparse, re, subprocess, json
import numpy as np, cv2


def ocr(img):
    cv2.imwrite('/tmp/claude-0/s/860761586093/scratchpad/video70/_qa.png', img)
    return subprocess.run(['tesseract', '/tmp/claude-0/s/860761586093/scratchpad/video70/_qa.png', 'stdout', '--psm', '7'],
                          capture_output=True, text=True).stdout

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--fps", type=float, default=4)
ap.add_argument("--t0", type=float, default=0); ap.add_argument("--t1", type=float, default=326.2)
ap.add_argument("--y0", type=int, default=846); ap.add_argument("--y1", type=int, default=918)
a = ap.parse_args()
vocab = {w for l in open("english_sents.txt") for w in re.findall(r"[a-z']{3,}", l.lower())}
W, H = 720, 1280
bh = a.y1 - a.y0
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a.t0), "-to", str(a.t1), "-i", a.video, "-vf",
                      f"fps={a.fps},crop={W}:{bh}:0:{a.y0}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
hits, k = [], 0
while True:
    b = p.stdout.read(W * bh)
    if len(b) < W * bh: break
    g = np.frombuffer(b, np.uint8).reshape(bh, W)
    t = a.t0 + k / a.fps; k += 1
    big = cv2.resize(g, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    found = []
    for img in (big,):
        txt = ocr(img).lower()
        found += [w for w in re.findall(r"[a-z']{3,}", txt) if w in vocab]
    found = sorted(set(found))
    if len(found) >= 2 or any(len(w) >= 6 for w in found):
        hits.append((round(t, 2), found))
print(len(hits), "suspicious samples of", k)
for h in hits: print(h)
json.dump(hits, open("qa70_hits.json", "w"))
