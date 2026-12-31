"""Clean one NO/DA parent chunk from a text-free source on the same timeline (tf/tf_C.mp4: textfri_37 for b4 C2,
textfri_b5-C5 for b5 C5): inside each caption box (masks/L_C.json) take the text-free pixels. A box whose surroundings differ
from the text-free frame (a language-specific card, label or end card) is not pasted: those frames get LaMa instead.
usage: pastetf.py L C A B  -> clean/L_C/cAAAAAA.mp4"""
import json, os, subprocess, sys
import numpy as np, cv2
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7)
L, C, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
MODEL = "/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt"
out = f"clean/{L}_{C}/c{A:06d}.mp4"; os.makedirs(f"clean/{L}_{C}", exist_ok=True)
if os.path.exists(out): sys.exit()
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                               "-of", "json", f"par/{L}_{C}.mp4"], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; num, den = map(int, o["r_frame_rate"].split("/")); fps = num / den
n = B - A


def frames(p, start=0):
    """exact frames start..start+n-1 by frame number (a -ss seek lands one frame off on some 29.97 fps files)"""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", f"select=gte(n\\,{start})", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE); sz = W * H * 3
    for _ in range(n):
        b = pr.stdout.read(sz)
        if len(b) < sz: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.kill()


masks = json.load(open(f"masks/{L}_{C}.json"))
da_o, tf = frames(f"par/{L}_{C}.mp4", A), frames(f"tf/tf_{C}.mp4", A)
tmp = out + ".paste.mp4"
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", o["r_frame_rate"],
                        "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
flag, done, pad, ring = {}, 0, max(4, W // 150), max(8, W // 70)
for k, (d, c) in enumerate(zip(da_o, tf)):
    f = A + k; res = d.copy(); bad = []
    for x0, y0, x1, y1 in masks.get(str(f), []):
        x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
        X0, Y0, X1, Y1 = max(0, x0 - ring), max(0, y0 - ring), min(W, x1 + ring), min(H, y1 + ring)
        rg = np.ones((Y1 - Y0, X1 - X0), bool); rg[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = False
        A_, T_ = d[Y0:Y1, X0:X1].astype(int), c[Y0:Y1, X0:X1].astype(int)
        diff = np.abs(A_ - T_).max(2)[rg].mean()
        if diff > 22: bad.append([x0, y0, x1, y1]); continue
        res[y0:y1, x0:x1] = c[y0:y1, x0:x1]
    if bad: flag[str(k)] = masks[str(f)]                             # the whole frame goes to LaMa with all its boxes
    enc.stdin.write(np.ascontiguousarray(res if not bad else d).tobytes()); done += 1
enc.stdin.close(); enc.wait()
assert done == n, (done, n)
if flag:
    json.dump(flag, open(out + ".flag.json", "w"))
    r = subprocess.run(["/usr/bin/python3", "tools/lama_fast.py", tmp, out + ".flag.json", out + ".lama.mp4", "--model", MODEL,
                        "--start", "0", "--end", str(n), "--scale", "0.5"], env=dict(os.environ, LAMA_THREADS="2"), capture_output=True)
    if r.returncode: print(r.stderr[-800:].decode()); sys.exit(1)
    os.replace(out + ".lama.mp4", out); os.remove(tmp); os.remove(out + ".flag.json")
else:
    os.replace(tmp, out)
print(f"{L} {C} {A}: {n} frames, LaMa on {len(flag)} (text-free source)")
