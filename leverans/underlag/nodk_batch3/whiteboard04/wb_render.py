# Render the NO/DA whiteboard into ad 04: video29 frames (English) -> remove the animation's own captions ->
# anim.render with WB_LANG text -> upscale to 1080x1920 -> replace SV-04 clean frames 214..1709.
# SV frame k = video29 frame k for k <= 1660, k + 63 for k >= 1661 (63 frames were cut there).
# usage: WB_LANG=no python3 wb_render.py ../nodk/clean/04_video29_clean.mp4 out_no.mp4 [K0 K1]
import os, sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, '.')
import anim
from frames import get_frames
from scipy import ndimage as ndi
base, out = sys.argv[1], sys.argv[2]
K0, K1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (214, 1709)
CUT, SKIP = 1660, 63
SHOW = json.load(open('show.json'))
keys = sorted(set(it['n'] for it in anim.ITEMS if it['id'] in anim.TR))
KF = get_frames('dl/src_orig.mp4', keys)
items = []
for it in anim.ITEMS:
    if it['id'] not in anim.TR: continue
    I = anim.Item(it, KF[it['n']]); I.show = {int(k): v for k, v in SHOW.get(it['id'], {}).items()}; items.append(I)
print(len(items), 'items', flush=True)

def nocaps(f, base1080):
    """Remove the animation's own captions (black text, rows ~806-842). Glyphs fully inside the caption rows are
    inpainted; if the hand/pen crosses the caption rows, take those rows from the LaMa-cleaned SV frame instead."""
    band = f[800:846]
    dark = band.max(axis=2) < 240
    lab, n = ndi.label(dark)
    if n == 0: return f
    sl = ndi.find_objects(lab)
    m = np.zeros_like(dark); cross = 0
    for i, s in enumerate(sl):
        if s[0].start > 2 and s[0].stop < dark.shape[0] - 2:   # glyphs lie fully inside the caption rows
            m[s][lab[s] == i + 1] = True
        elif (lab[s] == i + 1).sum() > 300:
            cross += 1
    g = f.copy()
    if cross:
        alt = cv2.resize(base1080, (720, 1280), interpolation=cv2.INTER_AREA)
        g[796:852] = alt[796:852]
        return g
    if not m.any(): return f
    m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8))
    g[790:856] = cv2.inpaint(np.ascontiguousarray(f[790:856]), np.pad(m, ((10, 10), (0, 0))), 3, cv2.INPAINT_TELEA)
    return g

W0, H0, W1, H1 = 720, 1280, 1080, 1920
v29 = lambda: subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'dl/src_orig.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
dv = v29(); vn = -1
def vframe(n):
    global vn
    while vn < n:
        b = dv.stdout.read(W0 * H0 * 3); vn += 1
    return np.frombuffer(b, np.uint8).reshape(H0, W0, 3)
db = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
fps = '24000/1001'
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W1}x{H1}', '-r', fps, '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
k = 0
while True:
    b = db.stdout.read(W1 * H1 * 3)
    if len(b) < W1 * H1 * 3: break
    if K0 <= k <= K1:
        n = k if k <= CUT else k + SKIP
        f = nocaps(vframe(n), np.frombuffer(b, np.uint8).reshape(H1, W1, 3))
        o = anim.render(f, n, items)
        b = cv2.resize(o, (W1, H1), interpolation=cv2.INTER_LANCZOS4).tobytes()
    enc.stdin.write(b); k += 1
    if k % 200 == 0: print('frame', k, flush=True)
enc.stdin.close(); enc.wait(); db.wait()
print('WB_DONE', out, k, 'frames', flush=True)
