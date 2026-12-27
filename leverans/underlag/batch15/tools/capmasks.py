"""LaMa masks for our own burned-in Swedish captions.
mode outline: white text with a black outline (standard captions); mode pill: white boxes with black text.
usage: capmasks.py SRC OUT.json Y0 Y1 [outline|pill]"""
import sys, json, subprocess, numpy as np, cv2
src, out, y0f, y1f = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
mode = sys.argv[5] if len(sys.argv) > 5 else 'outline'
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',src],capture_output=True,text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; Y0, Y1 = int(y0f*H), int(y1f*H); s = W / 720
pr = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
masks = {}; i = 0
while True:
    b = pr.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    img = np.frombuffer(b,np.uint8).reshape(H,W,3)[Y0:Y1]
    rects = []
    if mode == 'outline':
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        white = ((hsv[:,:,2] > 210) & (hsv[:,:,1] < 45)).astype(np.uint8)
        dark = cv2.dilate((hsv[:,:,2] < 70).astype(np.uint8), np.ones((7,7),np.uint8))
        txt = cv2.morphologyEx(white & dark, cv2.MORPH_CLOSE, np.ones((int(15*s),int(45*s)),np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(txt)
        for j in range(1, n):
            x, y, w, h, a = st[j]
            if a < 250*s*s or h < 14*s or h > 0.08*H: continue
            p = int(12*s); rects.append([int(max(0,x-p)), int(max(0,Y0+y-p)), int(min(W,x+w+p)), int(min(H,Y0+y+h+p))])
    else:
        for thr in (215, 240):
            wh = (img.min(2) > thr).astype(np.uint8)
            wh = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(wh)
            for j in range(1, n):
                x, y, w, h, a = st[j]
                if 0.02*H <= h <= 0.09*H and w >= 0.08*W and a >= 0.55*w*h:
                    rects.append([int(max(0,x-6)), int(max(0,Y0+y-6)), int(min(W,x+w+6)), int(min(H,Y0+y+h+6))])
    if rects: masks[i] = rects
    i += 1
n = i
# hold one frame either side (fades), bridge short dropouts at the same place
full = {}
for f, r in masks.items():
    for g in (f-1, f, f+1):
        if 0 <= g < n: full.setdefault(g, []).extend(r)
fs = sorted(masks)
for a, b2 in zip(fs, fs[1:]):
    if 1 < b2 - a <= 6:
        u = [min(r[0] for r in masks[a]+masks[b2]), min(r[1] for r in masks[a]+masks[b2]), max(r[2] for r in masks[a]+masks[b2]), max(r[3] for r in masks[a]+masks[b2])]
        for g in range(a+1, b2): full.setdefault(g, []).append(u)
json.dump({str(k): v for k, v in full.items()}, open(out, 'w'))
print(src, 'frames', n, 'masked', len(full))
