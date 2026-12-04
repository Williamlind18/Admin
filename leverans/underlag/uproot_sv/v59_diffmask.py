"""Per-frame extent of what Vmake changed in the caption band (src vs vmake), as LaMa masks.
usage: v59_diffmask.py SRC VMAKE OUT_extents.json"""
import sys, json, subprocess, numpy as np
src, vm, out = sys.argv[1:4]
W, Y0, BH = 720, 740, 120
def reader(p):
    cmd = ['ffmpeg', '-v', 'error', '-i', p, '-vf', f'crop={W}:{BH}:0:{Y0}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10**8)
    n = W * BH * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(BH, W, 3).astype(np.int16)
res = {}
for f, (a, b) in enumerate(zip(reader(src), reader(vm))):
    d = np.abs(a - b).max(2)  # BH x W
    big = d > 45
    rows = np.where(big.sum(1) > 6)[0]
    cols = np.where(big.sum(0) > 2)[0]
    if len(cols) < 15 or len(rows) < 4:
        continue
    # trim isolated columns: keep the span holding 98% of changed pixels
    cs = big.sum(0).cumsum(); tot = cs[-1]
    x0 = int(np.searchsorted(cs, tot * 0.01)); x1 = int(np.searchsorted(cs, tot * 0.99))
    rs = big.sum(1).cumsum(); y0 = int(np.searchsorted(rs, rs[-1] * 0.01)); y1 = int(np.searchsorted(rs, rs[-1] * 0.99))
    res[f] = [x0, y0 + Y0, x1, y1 + Y0, int(tot)]
json.dump({str(k): v for k, v in res.items()}, open(out, 'w'))
print('frames', f + 1, 'changed', len(res))
