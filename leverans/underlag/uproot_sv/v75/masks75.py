"""masks75.py: LaMa masks for video75 = caption pills (pilldetect.json, gap-filled, neighbour union) + Uproot's graphics
(fixed rectangles per frame range) + the EWG badge (per-frame bbox of its bright green ring)."""
import json, subprocess, numpy as np
S = '/tmp/claude-0/s/088234394265/scratchpad/v75/'
W, H, NCLEAN = 720, 1280, 3850
P = {int(k): v for k, v in json.load(open(S + 'pills.json')).items()}
M = {}
def add(f, r):
    if 0 <= f < NCLEAN: M.setdefault(f, []).append([max(0, r[0]), max(0, r[1]), min(W, r[2]), min(H, r[3])])
# captions: union of pills in the band, padded, symmetric around x=360, neighbours, gaps <= 8 frames
half = {}
for f, rs in P.items():
    rs = [r for r in rs if 760 <= (r[1] + r[3]) / 2 <= 900]
    if rs: half[f] = max(max(360 - r[0], r[2] - 360) for r in rs) + 6
ks = sorted(half)
for a, b in zip(ks, ks[1:]):
    if 1 < b - a <= 8:
        for g in range(a + 1, b): half[g] = max(half[a], half[b])
CAPS = {int(k): v for k, v in json.load(open(S + 'caps_v75.json')).items()}   # pills2_75.py: text-next-to-white detector
for f in range(NCLEAN):
    hs = [half.get(g, 0) for g in (f - 1, f, f + 1)]
    pd = max(hs)
    if f in CAPS:
        t = 360 - CAPS[f][0][0]
        if pd == 0:   # no pill detection here: cap the text detector by the widest detected pill within 20 frames
            nb = [half[g] for g in range(f - 20, f + 21) if g in half]
            t = min(t, max(nb) + 10) if nb else min(t, 290)
        hs.append(t)
    h = min(360, max(hs))
    if h > 0: add(f, [360 - h, 810, 360 + h, 874])
G = [  # (first, last, rect)
 (128, 199, [425, 140, 705, 470]),     # Uproot box flying in, split 1
 (874, 1017, [425, 160, 705, 465]),    # Uproot box, split 2
 (1114, 1195, [140, 235, 585, 455]),   # INVENTED 1904
 (1394, 1467, [125, 235, 595, 470]),   # CLEANS ONLY 20%
 (1467, 1601, [145, 195, 575, 605]),   # DEMOLISHES THE 80% + Uproot box
 (2033, 2084, [90, 470, 670, 770]),    # ALPHA AMYLASE
 (2134, 2170, [50, 560, 705, 730]),    # PROTEASE
 (2251, 2310, [120, 540, 630, 750]),   # LIPASE
 (2979, 3017, [100, 1160, 640, 1232]), # source subtitle "to make sure that"
 (3066, 3193, [55, 270, 300, 355]),    # 2 DAYS
 (3139, 3193, [365, 270, 715, 355]),   # 2 MONTHS +
 (3242, 3299, [155, 280, 665, 835]),   # BUY 2 GET 2 FREE + Uproot boxes
 (3310, 3385, [150, 465, 625, 865]),   # $9.99 per box + FREE SHIPPING
 (3386, 3427, [185, 550, 535, 730]),   # $20
 (3456, 3530, [125, 950, 595, 1008]),  # empty grey pill under the caption
 (3560, 3683, [125, 445, 605, 765]),   # 60 DAY MONEY BACK GUARANTEE
]
for a, b, r in G:
    for f in range(a, b + 1): add(f, r)
# EWG ring: per-frame bbox of bright green pixels, padded
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', S + 'src/video75.mp4', '-vf', 'select=between(n\\,2540\\,2705)', '-vsync', '0',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
ewg = {}
for f in range(2540, 2706):
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(int)
    m = (a[..., 1] > 170) & (a[..., 0] < 140) & (a[..., 1] - a[..., 2] > 50)
    m[:150] = False; m[1100:] = False
    ys, xs = np.where(m)
    if len(ys) > 150:
        y0, y1 = np.percentile(ys, [0.5, 99.5]); x0, x1 = np.percentile(xs, [0.5, 99.5])
        ewg[f] = [int(x0) - 30, int(y0) - 30, int(x1) + 45, int(y1) + 30]
for f, r in ewg.items(): add(f, r)
json.dump({str(k): v for k, v in sorted(M.items())}, open(S + 'masks_v75.json', 'w'))
json.dump({str(k): v for k, v in sorted(ewg.items())}, open(S + 'ewg_boxes.json', 'w'))
print('masked frames', len(M), 'caption frames', len(half), 'ewg frames', len(ewg), min(ewg), max(ewg))
miss = [f for f in range(NCLEAN) if not any(r[1] == 810 for r in M.get(f, []))]
print('frames without caption mask', len(miss), miss[:40])
