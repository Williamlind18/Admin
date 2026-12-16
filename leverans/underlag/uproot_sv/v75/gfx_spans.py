import subprocess, numpy as np, json
W, H = 720, 1280
src = 'src/video75.mp4'
R = {  # name: (x0,y0,x1,y1, test)
 'affresh_box': (90, 190, 280, 440, 'green'),
 'uproot_box_R': (420, 190, 670, 440, 'teal'),
 'inv1904': (150, 250, 570, 440, 'white'),
 'p20': (120, 240, 600, 470, 'red'),
 'p80': (120, 200, 600, 620, 'cyan'),
 'enz_cyan': (80, 450, 640, 820, 'cyan'),
 'enz_red': (80, 450, 640, 820, 'red'),
 'ewg': (60, 250, 700, 1050, 'green2'),
 'days_red': (40, 260, 320, 350, 'red'),
 'months_cyan': (360, 260, 715, 350, 'cyan'),
 'buy_cyan': (60, 440, 660, 650, 'cyan'),
 'p999': (150, 480, 600, 760, 'teal'),
 'p20usd': (180, 540, 540, 730, 'red'),
 'day60': (130, 440, 600, 770, 'cyan'),
}
def test(a, kind):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    if kind == 'green': m = (g > 150) & (r < 170) & (b < 90) & (g - r > 30)
    elif kind == 'green2': m = (g > 200) & (r < 120) & (b < 160) & (g - b > 60)
    elif kind == 'teal': m = (r < 130) & (g > 150) & (b > 150) & (g - r > 60)
    elif kind == 'white': m = (r > 235) & (g > 235) & (b > 235)
    elif kind == 'red': m = (r > 170) & (g < 70) & (b < 70)
    elif kind == 'cyan': m = (r < 120) & (g > 190) & (b > 190)
    return m.mean()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
S = {k: [] for k in R}
f = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    for k, (x0, y0, x1, y1, kind) in R.items(): S[k].append(test(img[y0:y1, x0:x1], kind))
    f += 1
np.save('fr/gfx_scores.npy', np.array([S[k] for k in R]))
json.dump(list(R), open('fr/gfx_names.json', 'w'))
for k in R:
    s = np.array(S[k]); thr = max(0.01, 0.3 * np.percentile(s, 99.5))
    on = s > thr; runs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j + 1 < len(on) and on[j + 1]: j += 1
            if j - i >= 3: runs.append((i, j, round(i / 30, 2), round(j / 30, 2)))
            i = j + 1
        else: i += 1
    print(k, f'thr {thr:.3f}', runs[:12])
