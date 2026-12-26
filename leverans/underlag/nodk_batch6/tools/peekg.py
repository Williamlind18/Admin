"""peekg.py OUT.png W COLS SRC:t,t SRC:t ...  -> wrapped grid of frames, labelled key@t."""
import subprocess, sys, os, numpy as np, cv2
out, W, C = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); tiles = []
for spec in sys.argv[4:]:
    src, ts = spec.rsplit(":", 1)
    for t in ts.split(","):
        b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", t, "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(b, np.uint8), 1) if b else np.zeros((100, 100, 3), np.uint8)
        im = cv2.resize(im, (W, int(im.shape[0] * W / im.shape[1])))
        cv2.putText(im, os.path.basename(src).split('.')[0] + "@" + t, (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2); tiles.append(im)
H = max(t.shape[0] for t in tiles)
tiles = [cv2.copyMakeBorder(t, 0, H - t.shape[0] + 2, 0, 2, cv2.BORDER_CONSTANT, value=(255, 0, 255)) for t in tiles]
tiles += [np.zeros_like(tiles[0])] * ((-len(tiles)) % C)
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + C]) for i in range(0, len(tiles), C)])); print(out, len(tiles))
