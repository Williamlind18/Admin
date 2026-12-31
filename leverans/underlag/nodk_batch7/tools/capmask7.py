"""Caption boxes for LaMa: white glyphs with a dark outline inside a horizontal band.
usage: capmask7.py VIDEO OUT.json F0 F1 BANDS  (BANDS = 'y0:y1[@fa-fb],...' as fractions of H; @range limits a band to
frames fa..fb). Writes {frame: [[x0,y0,x1,y1], ...]} in full-resolution pixels; boxes are unioned over +-2 frames."""
import sys, json, subprocess, numpy as np, cv2
v, out, F0, F1, bands = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                    '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip().split(',')
W, H = int(o[0]), int(o[1]); num, den = map(int, o[2].split('/')); fps = num / den
B = []
for b in bands.split(','):
    rng = None
    if '@' in b:
        b, r = b.split('@'); rng = tuple(int(x) for x in r.split('-'))
    y0, y1 = (float(x) for x in b.split(':'))
    B.append((int(y0 * H), int(y1 * H), rng))
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{(F0 - 0.5) / fps:.5f}', '-i', v, '-frames:v', str(F1 - F0),
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
n = W * H * 3; raw = {}
k3 = np.ones((3, 3), np.uint8); kd = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(W / 120) | 1, int(W / 120) | 1))
for f in range(F0, F1):
    buf = p.stdout.read(n)
    if len(buf) < n: break
    im = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    boxes = []
    for y0, y1, rng in B:
        if rng and not (rng[0] <= f <= rng[1]): continue
        s = im[y0:y1]
        white = (s.min(2) > 205).astype(np.uint8)
        dark = (s.max(2) < 80).astype(np.uint8)
        near = cv2.dilate(dark, kd)
        txt = white & near
        txt = cv2.morphologyEx(txt, cv2.MORPH_OPEN, k3)
        cols = np.nonzero(txt.sum(0) > 0)[0]; rows = np.nonzero(txt.sum(1) > 1)[0]
        if txt.sum() < W * 0.02 or len(cols) < W * 0.03: continue
        # keep the main horizontal cluster (glyph runs no more than ~6% W apart)
        gaps = np.diff(cols); splits = np.nonzero(gaps > W * 0.06)[0]
        runs = np.split(cols, splits + 1); run = max(runs, key=lambda r: txt[:, r].sum())
        rr = np.nonzero(txt[:, run].sum(1) > 0)[0]
        pad = int(W * 0.022)
        boxes.append([max(0, int(run.min()) - pad), max(0, y0 + int(rr.min()) - pad),
                      min(W, int(run.max()) + pad), min(H, y0 + int(rr.max()) + pad)])
    raw[f] = boxes
p.stdout.close(); p.wait()
res = {}
for f in raw:
    bx = [b for g in range(f - 2, f + 3) for b in raw.get(g, [])]
    if not bx: continue
    # union per band (boxes overlapping vertically are merged)
    bx.sort(key=lambda b: b[1]); merged = []
    for b in bx:
        if merged and b[1] <= merged[-1][3]:
            m = merged[-1]; merged[-1] = [min(m[0], b[0]), min(m[1], b[1]), max(m[2], b[2]), max(m[3], b[3])]
        else: merged.append(list(b))
    res[f] = merged
json.dump({str(k): v for k, v in res.items()}, open(out, 'w'))
print(out, 'frames with boxes', len(res), 'of', len(raw))
