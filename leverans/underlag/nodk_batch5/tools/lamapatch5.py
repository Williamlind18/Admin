"""LaMa-repair only the masked frames of a video and write them as overlay sequences (one item per run of frames) in
overlay_bake format, so the repair rides along with the next bake instead of re-encoding the whole video.
usage: lamapatch5.py SRC MASKS.json OUTDIR --model big-lama.pt"""
import json, os, subprocess, sys, time
import numpy as np, torch, cv2
src, mk, od = sys.argv[1], sys.argv[2], sys.argv[3]; model_p = sys.argv[sys.argv.index('--model') + 1]
torch.set_num_threads(int(os.environ.get('LAMA_THREADS', '3')))
model = torch.jit.load(model_p, map_location='cpu').eval()
M = {int(k): v for k, v in json.load(open(mk)).items()}
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fps = o['width'], o['height'], eval(o['r_frame_rate'])
def inpaint(img, rects):
    ys0 = min(r[1] for r in rects); ys1 = max(r[3] for r in rects)
    c0 = max(0, (ys0 - 64) // 8 * 8); c1 = min(H, ((ys1 + 64 + 7) // 8) * 8)
    xs0 = min(r[0] for r in rects); xs1 = max(r[2] for r in rects)
    d0 = max(0, (xs0 - 96) // 8 * 8); d1 = min(W, ((xs1 + 96 + 7) // 8) * 8)
    crop = img[c0:c1, d0:d1]; m = np.zeros(crop.shape[:2], np.float32)
    for x0, y0, x1, y1 in rects: m[max(0, y0 - c0):max(0, y1 - c0), max(0, x0 - d0):max(0, min(W, x1) - d0)] = 1
    ch, cw = crop.shape[:2]; ph, pw = (-ch) % 8, (-cw) % 8
    cp = np.pad(crop, ((0, ph), (0, pw), (0, 0)), mode='reflect') if ph or pw else crop
    mp = np.pad(m, ((0, ph), (0, pw))) if ph or pw else m
    h2, w2 = int(round(cp.shape[0] * 0.5 / 8)) * 8, int(round(cp.shape[1] * 0.5 / 8)) * 8
    cps = cv2.resize(np.ascontiguousarray(cp), (w2, h2), interpolation=cv2.INTER_AREA); mps = (cv2.resize(mp, (w2, h2)) > 0.01).astype(np.float32)
    with torch.no_grad():
        out = model(torch.from_numpy(cps).permute(2, 0, 1)[None].float() / 255, torch.from_numpy(mps)[None, None])[0].permute(1, 2, 0).clamp(0, 1).numpy()
    out = cv2.resize(out, (cp.shape[1], cp.shape[0]), interpolation=cv2.INTER_CUBIC)[:ch, :cw] * 255
    return out, m, (c0, c1, d0, d1)
os.makedirs(od, exist_ok=True)
frames = sorted(M); runs = []; cur = []
for f in frames:
    if cur and f != cur[-1] + 1: runs.append(cur); cur = []
    cur.append(f)
if cur: runs.append(cur)
start = {r[0]: r for r in runs}
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
items = []; i = 0; t0 = time.time(); done = 0; last = frames[-1] if frames else -1
while i <= last:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in M:
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        out, m, (c0, c1, d0, d1) = inpaint(img, M[i])
        ov = np.zeros((H, W, 4), np.uint8); ov[c0:c1, d0:d1, :3] = out.astype(np.uint8); ov[c0:c1, d0:d1, 3] = (m * 255).astype(np.uint8)
        run = next(r for r in runs if r[0] <= i <= r[-1]); d = os.path.join(od, f'r{run[0]:05d}'); os.makedirs(d, exist_ok=True)
        cv2.imwrite(os.path.join(d, f'{i - run[0]:04d}.png'), cv2.cvtColor(ov, cv2.COLOR_RGBA2BGRA)); done += 1
        if done % 100 == 0: print('patched', done, 'of', len(frames), f'{time.time() - t0:.0f}s', flush=True)
    i += 1
p.stdout.close(); p.terminate()
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(os.path.join(od, 'spec.json')))))
for r in runs:
    items.append(dict(kind='seq', pattern=os.path.relpath(os.path.join(os.path.abspath(od), f'r{r[0]:05d}', '%04d.png'), root), n=len(r), t0=round(r[0] / fps, 5), t1=round((r[-1] + 1) / fps, 5)))
json.dump(dict(items=items), open(os.path.join(od, 'spec.json'), 'w'), indent=1); print('done', done, 'runs', len(runs))
