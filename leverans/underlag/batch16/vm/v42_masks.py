#!/usr/bin/python3
"""v42_masks.py: LaMa-masker för video42. Piller ur pilldetect (video42_pills.json) + svart text på vitt i samma band
(för bildrutor där pillret smälter ihop med en vit bakgrund), utjämnat över tid."""
import json, subprocess, numpy as np, cv2
SRC = 'video42.mp4'; W, H = 720, 1280; Y0, Y1 = 780, 866
P = {int(k): v for k, v in json.load(open('video42_pills.json')).items()}
pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
T = {}; i = 0
while True:
    b = pr.stdout.read(W * H)
    if len(b) < W * H: break
    g = np.frombuffer(b, np.uint8).reshape(H, W)[Y0:Y1]
    white = (g > 205).astype(np.uint8); dark = (g < 95).astype(np.uint8)
    txt = dark & cv2.dilate(white, np.ones((5, 5), np.uint8))                       # mörka pixlar intill vitt
    txt = cv2.morphologyEx(txt, cv2.MORPH_CLOSE, np.ones((3, 31), np.uint8))        # bokstäver -> rad
    n, lab, st, _ = cv2.connectedComponentsWithStats(txt)
    r = []
    for j in range(1, n):
        x, y, w, h, a = st[j]
        if not (40 <= w <= 560 and 9 <= h <= 34): continue
        if not (150 < x + w / 2 < 570): continue                                    # undertexten är centrerad
        if white[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6].mean() < 0.45: continue   # vitt runt texten
        r.append([max(0, x - 22), Y0 + max(0, y - 16), min(W, x + w + 22), min(H, Y0 + y + h + 16)])
    if r: T[i] = r
    i += 1
N = i
M = {}
for k in range(N):
    r = list(P.get(k, [])) + list(T.get(k, []))
    if r:
        x0 = min(a[0] for a in r); y0 = min(a[1] for a in r); x1 = max(a[2] for a in r); y1 = max(a[3] for a in r)
        M[k] = [x0, max(778, y0), x1, min(872, y1)]
# utjämning: en bildruta utan mask mellan maskade (inom 3) får grannarnas union; varje mask tar med grannarnas bredd (±1)
O = {}
for k in range(N):
    nb = [M[j] for j in range(k - 3, k + 4) if j in M]
    if k in M or (any(j in M for j in range(k - 3, k)) and any(j in M for j in range(k + 1, k + 4))):
        near = [M[j] for j in (k - 1, k, k + 1) if j in M] or nb
        O[str(k)] = [[int(min(a[0] for a in near)), int(min(a[1] for a in near)), int(max(a[2] for a in near)), int(max(a[3] for a in near))]]
json.dump(O, open('video42_masks.json', 'w'))
print('bildrutor', N, 'piller', len(P), 'text', len(T), 'endast text', len(set(T) - set(P)), 'masker', len(O))
