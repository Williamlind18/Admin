"""ovprev.py KEY BASE NAME IDX [NAME IDX ...] OUT.jpg: base frame + seq overlay frame, side by side with the Swedish frame."""
import sys, json, subprocess
import numpy as np, cv2
k, base = sys.argv[1], sys.argv[2]; args = sys.argv[3:-1]; out = sys.argv[-1]
sp = json.load(open(f"rl/ov/{k}/spec.json"))["items"]
tiles = []
for name, idx in zip(args[::2], args[1::2]):
    it = [x for x in sp if x.get("pattern", "").split("/")[2:3] == [name] or x.get("name") == name][-1]
    idx = int(idx); fps = 30.0
    t = it["t0"] + (idx - 1) / fps if it["kind"] == "seq" else (it["t0"] + it["t1"]) / 2
    def grab(p):
        r = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.4f}","-i",p,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
        return cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR)
    b = grab(base).astype(float); s = grab(f"sv/{k}.mp4")
    png = f"rl/{it['pattern'] % idx}" if it["kind"] == "seq" else f"rl/{it['file']}"
    o = cv2.imread(png, cv2.IMREAD_UNCHANGED).astype(float)
    x, y = it.get("x", 0), it.get("y", 0); h, w = o.shape[:2]
    a = o[..., 3:4] / 255; b[y:y+h, x:x+w] = b[y:y+h, x:x+w] * (1 - a) + o[..., :3] * a
    pair = np.hstack([s, np.full((s.shape[0], 8, 3), 255, np.uint8), b.astype(np.uint8)])
    sc = 360 / s.shape[1]; pair = cv2.resize(pair, (int(pair.shape[1] * sc), int(pair.shape[0] * sc)))
    cv2.putText(pair, f"{name} {t:.2f}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2); tiles.append(pair)
W = max(t.shape[1] for t in tiles)
cv2.imwrite(out, np.vstack([np.pad(t, ((0, 6), (0, W - t.shape[1]), (0, 0)), constant_values=40) for t in tiles]), [cv2.IMWRITE_JPEG_QUALITY, 82])
