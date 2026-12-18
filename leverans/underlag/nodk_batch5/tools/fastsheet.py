"""Fast contact sheet in one ffmpeg pass. usage: fastsheet.py VIDEO OUT.png STEP [T0 T1] [--w 120]"""
import subprocess, sys, numpy as np, cv2
a = sys.argv[1:]; w = 120
if '--w' in a: i = a.index('--w'); w = int(a[i + 1]); del a[i:i + 2]
src, out, step = a[0], a[1], float(a[2]); t0 = float(a[3]) if len(a) > 3 else 0.0; t1 = float(a[4]) if len(a) > 4 else None
W, H = (int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split(','))
h = int(round(w * H / W / 2) * 2)
cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t0}'] + (['-to', f'{t1}'] if t1 else []) + ['-i', src, '-vf', f'fps=1/{step}:round=down,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
b = subprocess.run(cmd, capture_output=True).stdout
fr = np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)
tiles = []
for i, f in enumerate(fr):
    im = f.copy(); t = t0 + i * step
    cv2.putText(im, f'{t:.0f}' if step >= 1 else f'{t:.1f}', (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    tiles.append(cv2.copyMakeBorder(im, 0, 1, 0, 1, cv2.BORDER_CONSTANT, value=(255, 0, 255)))
cols = 12
rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.vstack(rows)); print(out, len(tiles))
