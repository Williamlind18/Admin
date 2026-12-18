"""A static label PNG shown only where the Swedish white label is visible in each frame (handles wipe/pop in and out).
usage: wipe_label5.py SRC REF.png x0,y0,x1,y1 F0 F1 OUTDIR NAME   -> OUTDIR/NAME/%04d.png + OUTDIR/spec.json item"""
import json, os, subprocess, sys, numpy as np, cv2
src, refp, roi, F0, F1, od, name = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
ref = cv2.imread(refp, cv2.IMREAD_UNCHANGED)
ys, xs = np.where(ref[:, :, 3] > 0); lx0, ly0, lx1, ly1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{F0 / fps:.4f}', '-i', src, '-frames:v', str(F1 - F0), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
d = os.path.join(od, name); os.makedirs(d, exist_ok=True)
x0, y0, x1, y1 = roi; n = 0
for i in range(F1 - F0):
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3); hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    w = ((hsv[..., 2] >= 246) & (hsv[..., 1] <= 14)).astype(np.uint8); m = np.zeros_like(w); m[y0:y1, x0:x1] = w[y0:y1, x0:x1]
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    out = np.zeros((H, W, 4), np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if k > 1:
        j = max(range(1, k), key=lambda j: st[j][4])
        if st[j][4] > 300:
            bx, by, bw, bh = st[j][:4]
            a0x, a0y, a1x, a1y = max(lx0, bx - 3), max(ly0, by - 3), min(lx1, bx + bw + 3), min(ly1, by + bh + 3)
            if a1x > a0x and a1y > a0y: out[a0y:a1y, a0x:a1x] = ref[a0y:a1y, a0x:a1x]
    cv2.imwrite(os.path.join(d, f'{i:04d}.png'), out); n += 1
sp = os.path.join(od, 'spec.json'); so = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sp))))
pat = os.path.relpath(os.path.join(os.path.abspath(d), '%04d.png'), root)
so['items'] = [x for x in so['items'] if x['pattern'] != pat]
so['items'].append(dict(kind='seq', pattern=pat, n=n, t0=round(F0 / fps, 4), t1=round((F0 + n) / fps, 4)))
json.dump(so, open(sp, 'w'), indent=1); print(name, 'frames', n)
