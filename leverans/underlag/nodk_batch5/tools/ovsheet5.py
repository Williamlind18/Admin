"""Contact sheet of SRC with overlay_bake specs applied (check before baking).
usage: ovsheet5.py SRC SPEC.json T0 T1 STEP OUT.png [crop x0,y0,x1,y1] [cols]"""
import json, os, subprocess, sys, numpy as np, cv2
src, sp, t0, t1, step, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
crop = [int(v) for v in sys.argv[7].split(',')] if len(sys.argv) > 7 else None
cols = int(sys.argv[8]) if len(sys.argv) > 8 else 8
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sp))))
items = json.load(open(sp))['items']
f0 = int(round(t0 * fps)); n = int(round((t1 - t0) * fps))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / fps:.4f}', '-i', src, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
tiles = []; k = int(round(step * fps)) or 1
for i in range(n):
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i % k: continue
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32); f = f0 + i
    for it in items:
        a = int(round(it['t0'] * fps))
        if a <= f < a + it['n']:
            ov = cv2.imread(os.path.join(root, it['pattern'] % (f - a)), cv2.IMREAD_UNCHANGED)
            if ov is None: continue
            al = ov[..., 3:4] / 255.0; img = img * (1 - al) + ov[..., :3] * al
    im = img.astype(np.uint8)
    if crop: im = im[crop[1]:crop[3], crop[0]:crop[2]]
    s = 220 / im.shape[1]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    cv2.putText(im, f'{f / fps:.2f}', (4, 16), 0, 0.5, (0, 0, 255), 1); tiles.append(im)
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]))
