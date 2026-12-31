"""Clean one DA parent chunk from the cleaned NO chunk (same footage): inside each DA caption box (masks/da_C.json) take the
cleaned NO pixels. A box whose surroundings differ between DA and NO (a language-specific card, label or end card) is not
pasted: those frames get LaMa instead.  usage: pastechunk.py C A B  -> clean/da_C/cAAAAAA.mp4"""
import json, os, subprocess, sys
import numpy as np, cv2
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7)
C, A, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
MODEL = "/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt"
out = f"clean/da_{C}/c{A:06d}.mp4"
if os.path.exists(out): sys.exit()
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                               "-of", "json", f"par/da_{C}.mp4"], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; num, den = map(int, o["r_frame_rate"].split("/")); fps = num / den
n = B - A


def frames(p, start=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if start is not None: cmd += ["-ss", f"{(max(0, start - 3) + 0.3) / fps:.4f}"]
    cmd += ["-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE); sz = W * H * 3
    if start is not None:
        for _ in range(start - max(0, start - 3)): pr.stdout.read(sz)
    for _ in range(n):
        b = pr.stdout.read(sz)
        if len(b) < sz: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.kill()


masks = json.load(open(f"masks/da_{C}.json"))
da_o, no_o, no_c = frames(f"par/da_{C}.mp4", A), frames(f"par/no_{C}.mp4", A), frames(f"clean/no_{C}/c{A:06d}.mp4")
tmp = out + ".paste.mp4"
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", o["r_frame_rate"],
                        "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
flag, done, pad, ring = {}, 0, max(4, W // 150), max(8, W // 70)
for k, (d, a, c) in enumerate(zip(da_o, no_o, no_c)):
    f = A + k; res = d.copy(); bad = []
    for x0, y0, x1, y1 in masks.get(str(f), []):
        x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
        X0, Y0, X1, Y1 = max(0, x0 - ring), max(0, y0 - ring), min(W, x1 + ring), min(H, y1 + ring)
        rg = np.ones((Y1 - Y0, X1 - X0), bool); rg[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = False
        A_, N_, Cn = d[Y0:Y1, X0:X1].astype(int), a[Y0:Y1, X0:X1].astype(int), c[Y0:Y1, X0:X1].astype(int)
        same = (np.abs(N_ - Cn).max(2) < 8) & rg                     # ring pixels the NO clean left untouched = true footage
        diff = np.abs(A_ - N_).max(2)[same].mean() if same.sum() > 50 else 99
        if diff > 12: bad.append([x0, y0, x1, y1]); continue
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
print(f"da {C} {A}: {n} frames, LaMa on {len(flag)}")
