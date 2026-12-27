#!/usr/bin/env python3
"""segmask15.py SRC OUT.json pill|outline Y0 Y1 -> LaMa masks {frame: [[x0,y0,x1,y1],...]} for Uproot caption pills
(white box, black text) or white outline captions in the band Y0..Y1 (fractions of H); each box is also used on the
3 frames before and after, so fade-in/out frames are covered."""
import sys, json, subprocess, numpy as np, cv2
src, out, mode, y0f, y1f = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',src],capture_output=True,text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; Y0, Y1 = int(y0f*H), int(y1f*H)
def pills(img):
    band = img[Y0:Y1]; rects = []
    for thr in (205, 230):
        wh = (band.min(2) > thr).astype(np.uint8)
        wh = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(wh)
        for j in range(1, n):
            x, y, w, h, ar = st[j]
            if 0.018*H <= h <= 0.08*H and w >= 0.07*W and ar >= 0.5*w*h:
                sub = band[y:y+h, x:x+w].min(2)
                if (sub < 90).mean() < 0.01: continue          # a plain white object, no text inside
                rects.append([int(max(0,x-8)), int(max(0,Y0+y-8)), int(min(W,x+w+8)), int(min(H,Y0+y+h+8))])
    return rects
def outline(img):
    g = img[Y0:Y1].min(2).astype(np.int16); mx = img[Y0:Y1].max(2).astype(np.int16)
    dk = mx < 70; br = g > 210
    near = np.zeros_like(br)
    for s in (1, 2, 3):
        near[:, s:] |= br[:, :-s]; near[:, :-s] |= br[:, s:]; near[s:, :] |= br[:-s, :]; near[:-s, :] |= br[s:, :]
    hit = (dk & near).astype(np.uint8)
    reg = cv2.morphologyEx(hit, cv2.MORPH_CLOSE, np.ones((15, 31), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(reg); rects = []
    for j in range(1, n):
        x, y, w, h, ar = st[j]
        if w >= 40 and 14 <= h <= 0.12*H and hit[y:y+h, x:x+w].sum() > 120:
            rects.append([int(max(0,x-14)), int(max(0,Y0+y-14)), int(min(W,x+w+14)), int(min(H,Y0+y+h+14))])
    return rects
pr = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
m = {}; i = 0
while True:
    b = pr.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    img = np.frombuffer(b,np.uint8).reshape(H,W,3)
    r = pills(img) if mode == 'pill' else outline(img)
    if r: m[i] = r
    i += 1
full = {}
for f, r in m.items():
    for k in range(max(0, f-3), min(i, f+4)): full.setdefault(k, []).extend(r)
json.dump({str(k): v for k, v in sorted(full.items())}, open(out, 'w'))
print(src, i, 'frames,', len(m), 'with text')
