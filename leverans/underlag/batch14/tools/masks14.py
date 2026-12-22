#!/usr/bin/env python3
"""LaMa masks for the batch 14 parent footage. usage: masks14.py video52|video39|video61 SRC OUT.json
video52: white caption pills (0.60-0.72 H). video39: pills (0.66-0.76 H; 0.30-0.45 H at 50-62 s) and the white hook text
(0.20-0.36 H, first 7 s). video61: glowing text blocks (green glow), pills in the first 6 s, BEFORE/AFTER labels."""
import sys, json, subprocess, numpy as np, cv2
kind, src, out = sys.argv[1:4]
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','json',src],capture_output=True,text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; a_, b_ = o['r_frame_rate'].split('/'); FPS = float(a_) / float(b_)
def pills(img, y0f, y1f):
    Y0, Y1 = int(y0f*H), int(y1f*H); band = img[Y0:Y1]; rects = []
    for thr in (215, 240):
        wh = (band.min(2) > thr).astype(np.uint8)
        wh = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(wh)
        for j in range(1, n):
            x, y, w, h, ar = st[j]
            if 0.02*H <= h <= 0.09*H and w >= 0.08*W and ar >= 0.55*w*h:
                rects.append([int(max(0,x-6)), int(max(0,Y0+y-6)), int(min(W,x+w+6)), int(min(H,Y0+y+h+6))])
    return rects
def whitetext(img, y0f, y1f):
    Y0, Y1 = int(y0f*H), int(y1f*H); band = img[Y0:Y1]
    wh = ((band.min(2) > 205) & (band.max(2).astype(int) - band.min(2) < 40)).astype(np.uint8)
    reg = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((15, 41), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(reg); rects = []
    for j in range(1, n):
        x, y, w, h, ar = st[j]
        if w >= 60 and 12 <= h <= 0.12*H and wh[y:y+h, x:x+w].mean() > 0.12:
            rects.append([max(0,x-14), max(0,Y0+y-14), min(W,x+w+14), min(H,Y0+y+h+14)])
    return rects
def glow(img):
    a = img.astype(int)
    g = ((a[...,1] - np.maximum(a[...,0], a[...,2]) > 18) & (a[...,1] > 90)).astype(np.uint8)
    reg = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((25, 61), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(reg); rects = []
    for j in range(1, n):
        x, y, w, h, ar = st[j]
        if ar < 1500 or w < 90: continue
        rects.append([max(0,x-16), max(0,y-16), min(W,x+w+16), min(H,y+h+16)])
    return rects
pr = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
masks = {}; i = 0
while True:
    b = pr.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    img = np.frombuffer(b,np.uint8).reshape(H,W,3); t = i / FPS; r = []
    if kind == 'video52':
        r = pills(img, 0.60, 0.72)
    elif kind == 'video39':
        r = pills(img, 0.66, 0.76)
        if 50 <= t <= 62: r += pills(img, 0.30, 0.45)
        if t < 7.5: r += whitetext(img, 0.20, 0.36)
    elif kind == 'video61':
        if t > 43.3: break
        r = glow(img)
        if t < 6.5: r += pills(img, 0.15, 0.75)
    if r: masks[i] = r
    i += 1
n = i
full = {}
for f, r in masks.items():
    for g in (f-1, f, f+1):
        if 0 <= g < n: full.setdefault(g, []).extend(r)
fs = sorted(masks)
for a, b2 in zip(fs, fs[1:]):
    if 1 < b2 - a <= 6:
        u = [min(r[0] for r in masks[a]+masks[b2]), min(r[1] for r in masks[a]+masks[b2]), max(r[2] for r in masks[a]+masks[b2]), max(r[3] for r in masks[a]+masks[b2])]
        for g in range(a+1, b2): full.setdefault(g, []).append(u)
json.dump({str(k): [[int(x) for x in rr] for rr in v] for k, v in full.items()}, open(out, "w"))
print(kind, 'frames', n, 'masked', len(full), 'fps', round(FPS, 3))
