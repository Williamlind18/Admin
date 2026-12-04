"""Where did Vmake change the picture outside the caption band? Per frame bbox of |src-vmake|>45 in y<740 and y>860.
usage: v59_vmdiff_all.py SRC VMAKE OUT.json"""
import sys, json, subprocess, numpy as np, cv2
src, vm, out = sys.argv[1:4]
W, H = 720, 1280
def reader(p):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8)
    n = W * H * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
res = {}
for f, (a, b) in enumerate(zip(reader(src), reader(vm))):
    d = cv2.absdiff(a, b).max(2) > 45
    d[740:860] = False
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    if d.sum() < 150: continue
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(d, np.ones((15, 15), np.uint8)))
    boxes = [[int(x), int(y), int(x + w), int(y + h), int(a_)] for x, y, w, h, a_ in st[1:] if a_ > 400]
    if boxes: res[f] = boxes
json.dump({str(k): v for k, v in res.items()}, open(out, 'w'))
print('frames with changes outside band', len(res))
