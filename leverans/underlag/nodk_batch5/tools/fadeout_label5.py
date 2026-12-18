"""Swedish label that fades to a ghost: per frame inpaint its text (ink mask from a full-opacity frame) and blend the
new label PNG at the measured opacity.  usage: fadeout_label5.py SRC NEW.png REF_FRAME x0,y0,x1,y1 F0 F1 r0,r1,... OUTDIR NAME"""
import json, os, subprocess, sys, numpy as np, cv2
src, newp, RF, box, F0, F1, rs, od, name = sys.argv[1:10]
RF, F0, F1 = int(RF), int(F0), int(F1); x0, y0, x1, y1 = map(int, box.split(',')); rs = [float(v) for v in rs.split(',')]
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
def frames(a, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a / fps:.4f}', '-i', src, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
ref = cv2.cvtColor(frames(RF, 1)[0], cv2.COLOR_BGR2GRAY)
ink = np.zeros((H, W), np.uint8); ink[y0:y1, x0:x1] = (ref[y0:y1, x0:x1] < 150)
ink = cv2.dilate(ink, np.ones((5, 5), np.uint8))
new = cv2.imread(newp, cv2.IMREAD_UNCHANGED).astype(np.float32)
d = os.path.join(od, name); os.makedirs(d, exist_ok=True)
for i, fr in enumerate(frames(F0, F1 - F0)):
    r = rs[min(i, len(rs) - 1)]
    cl = cv2.inpaint(fr, ink * 255, 4, cv2.INPAINT_TELEA).astype(np.float32)
    a = new[:, :, 3:4] / 255.0 * r; out = cl * (1 - a) + new[:, :, :3] * a
    al = np.zeros((H, W), np.uint8); al[y0:y1, x0:x1] = 255
    cv2.imwrite(os.path.join(d, f'{i:04d}.png'), np.dstack([out.astype(np.uint8), al]))
sp = os.path.join(od, 'spec.json'); so = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sp))))
pat = os.path.relpath(os.path.join(os.path.abspath(d), '%04d.png'), root)
so['items'] = [x for x in so['items'] if x['pattern'] != pat]
so['items'].append(dict(kind='seq', pattern=pat, n=F1 - F0, t0=round(F0 / fps, 4), t1=round(F1 / fps, 4)))
json.dump(so, open(sp, 'w'), indent=1); print(name, 'frames', F1 - F0)
