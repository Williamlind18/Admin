"""Full-frame QA sheet: tiles every STEP s, 12 columns of 120x213.  usage: fullsheet.py VIDEO OUT.png STEP [T0 T1]"""
import subprocess, sys, numpy as np, cv2
src, out, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5; t1 = float(sys.argv[5]) if len(sys.argv) > 5 else d - 0.1
tiles = []
for t in np.arange(t0, t1, step):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=120:213", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    if not b: continue
    im = cv2.imdecode(np.frombuffer(b, np.uint8), 1); im = cv2.resize(im, (120, 213))
    cv2.putText(im, f"{t:.0f}", (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    tiles.append(cv2.copyMakeBorder(im, 0, 1, 0, 1, cv2.BORDER_CONSTANT, value=(255, 0, 255)))
cols = 12
rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.vstack(rows)); print(out, len(tiles))
