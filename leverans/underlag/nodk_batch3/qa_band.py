"""QA for caption removal: crops of the caption band every STEP s in a grid (4 columns).
usage: qa_band.py VIDEO OUT.png Y0 Y1 [STEP=4] [T0] [T1]   (Y0/Y1 as fractions of the height)"""
import subprocess, sys, numpy as np, cv2
src, out, y0, y1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
step = float(sys.argv[5]) if len(sys.argv) > 5 else 4.0
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
t0 = float(sys.argv[6]) if len(sys.argv) > 6 else 0.3; t1 = float(sys.argv[7]) if len(sys.argv) > 7 else d - 0.1
tiles = []
for t in np.arange(t0, t1, step):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    if not b: continue
    im = cv2.imdecode(np.frombuffer(b, np.uint8), 1); H, W = im.shape[:2]
    c = im[int(y0 * H):int(y1 * H)]; c = cv2.resize(c, (360, int(c.shape[0] * 360 / W)))
    cv2.putText(c, f"{t:.0f}", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
    tiles.append(cv2.copyMakeBorder(c, 0, 2, 0, 2, cv2.BORDER_CONSTANT, value=(255, 0, 255)))
cols = 4
rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.vstack(rows)); print(out, len(tiles))
