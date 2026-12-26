"""Per line of the Swedish v62 text blocks: per-frame ink extent (x0,x1) inside the line's band -> v62w/lines.json"""
import subprocess, json, numpy as np, cv2
W, H = 720, 1280
L = {  # name: (frame0, frame1, y0, y1)
 "b1l1": (125, 290, 205, 259), "b1l2": (125, 290, 260, 303), "b1l3": (125, 290, 305, 348),
 "b2l1": (288, 488, 214, 266), "b2l2": (288, 488, 276, 362),
 "b3l1": (486, 633, 210, 252), "b3l2": (486, 633, 265, 315),
 "b4l1": (634, 786, 226, 278), "b4l2": (634, 786, 298, 366), "b4l3": (634, 786, 366, 440),
 "b6l1": (1084, 1248, 716, 806), "b6l2": (1084, 1248, 807, 857), "b6l3": (1084, 1248, 876, 922), "b6l4": (1084, 1248, 934, 978),
 "b7l1": (1252, 1416, 215, 287), "b7l2": (1252, 1416, 287, 332), "b7l3": (1252, 1416, 845, 909), "b7l4": (1252, 1416, 910, 974)}
def rd(p):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
out = {k: [] for k in L}
for i, (s, t) in enumerate(zip(rd("sv/v62.mp4"), rd("tf/v62.mp4"))):
    if i > 1420: break
    for k, (f0, f1, y0, y1) in L.items():
        if not f0 <= i <= f1: continue
        d = (np.abs(s[y0:y1].astype(int) - t[y0:y1].astype(int)).max(2) > 60).astype(np.uint8)
        d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        c = np.where(d.sum(0) > 1)[0]
        out[k].append([i, int(c.min()) if len(c) else -1, int(c.max()) if len(c) else -1, int(d.sum())])
json.dump(out, open("v62w/lines.json", "w"))
for k, v in out.items():
    on = [r for r in v if r[3] > 80]
    if not on: print(k, "none"); continue
    a = on[0]; fin = max(on, key=lambda r: r[2] - r[1]); last = on[-1]
    # frame where width reaches 97% of the final
    wf = np.median([r[2] - r[1] for r in on[len(on)//2:]])
    full = next(r for r in on if r[2] - r[1] >= 0.97 * wf)
    print(f"{k}: on {a[0]} x{a[1]}-{a[2]} | full {full[0]} x{full[1]}-{full[2]} | last {last[0]} | medW {wf:.0f} | mid x{on[len(on)//2][1]}-{on[len(on)//2][2]}")
