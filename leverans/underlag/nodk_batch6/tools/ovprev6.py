"""Preview baked overlays on single frames: ovprev6.py BASE.mp4 LANG KEY OUT.png t,t,... [--png file:t0:t1 ...] (spec from ovl/LANG/ov/KEY/spec.json)"""
import json, os, subprocess, sys, numpy as np, cv2
base, lang, key, out, ts = sys.argv[1:6]
W0 = "/tmp/claude-0/s/088234394265/scratchpad/nodk6"
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",base],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a) / float(b)
items = []
sp = f"{W0}/ovl/{lang}/ov/{key}/spec.json"
if os.path.exists(sp):
    for it in json.load(open(sp))["items"]:
        if it.get("kind") == "seq": items.append(("seq", int(round(it["t0"] * fps)), it["n"], f"{W0}/ovl/{lang}/" + it["pattern"]))
args = sys.argv[6:]
for i, x in enumerate(args):
    if x == "--png":
        p, t0, t1 = args[i + 1].rsplit(":", 2); items.append(("png", int(round(float(t0) * fps)), int(round((float(t1) - float(t0)) * fps)), p))
tiles = []
for t in ts.split(","):
    f = int(round(float(t) * fps))
    fr = cv2.imdecode(np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",f"{(f + 0.01) / fps:.4f}","-i",base,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout,np.uint8),1).astype(np.float32)
    for kind, f0, n, pat in items:
        if f0 <= f < f0 + n:
            im = cv2.imread(pat % (f - f0) if kind == "seq" else pat, cv2.IMREAD_UNCHANGED)
            if im is None: continue
            if im.shape[:2] != (H, W): im = cv2.resize(im, (W, H))
            if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
            al = im[..., 3:4].astype(np.float32) / 255; fr = fr * (1 - al) + im[..., :3] * al
    fr = cv2.resize(fr.astype(np.uint8), (240, int(H * 240 / W)))
    cv2.putText(fr, t, (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2); tiles.append(fr)
cv2.imwrite(out, np.hstack(tiles)); print(out)
