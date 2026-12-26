"""Swedish caption height per SRT cue (streamed at 360 px wide). usage: capmap6.py KEY [pill]  -> work/capmap_KEY.json [[t0,t1,y|null]]"""
import sys, re, json, subprocess, numpy as np, cv2
k = sys.argv[1]; pill = len(sys.argv) > 2 and sys.argv[2] == "pill"
src = f"sv/{k}.mp4"
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','json',src],capture_output=True,text=True).stdout)['streams'][0]
W0, H0 = o['width'], o['height']; fps = eval(o['r_frame_rate'])
W = 360; H = int(round(H0 * W / W0 / 2) * 2); s = W / 720
cues = []
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); g = [int(x) for x in re.findall(r'\d+', L[1])][:8]
    cues.append([g[0]*3600+g[1]*60+g[2]+g[3]/1000, g[4]*3600+g[5]*60+g[6]+g[7]/1000])
want = {}
step = max(1, int(round(fps / 5)))
for f in range(0, int(cues[-1][1] * fps) + 1, step): want[f] = [f]
p = subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'], stdout=subprocess.PIPE)
res = {}
fi = 0; mx = max(want) if want else 0
while fi <= mx:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    if fi in want:
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3); hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        if not pill:
            white = ((hsv[:,:,2] > 210) & (hsv[:,:,1] < 45)).astype(np.uint8)
            dark = cv2.dilate((hsv[:,:,2] < 70).astype(np.uint8), np.ones((3,3),np.uint8))
            txt = cv2.morphologyEx(white & dark, cv2.MORPH_CLOSE, np.ones((max(3,int(15*s)),max(5,int(45*s))),np.uint8))
        else:
            wb = ((hsv[:,:,2] > 240) & (hsv[:,:,1] < 25)).astype(np.uint8)
            txt = cv2.morphologyEx(wb, cv2.MORPH_OPEN, np.ones((max(3,int(9*s)),max(5,int(30*s))),np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(txt); best = None
        for j in range(1, n):
            x, y, w, h, ar = st[j]
            if ar < 250*s*s or h < 14*s or h > 0.09*H or w > 0.97*W: continue
            if abs(x + w/2 - W/2) > 0.25*W: continue
            if best is None or ar > best[4]: best = (x, y, w, h, ar)
        res[fi] = (best[1] + best[3]/2) / H if best else None
    fi += 1
p.stdout.close(); p.wait()
out = [[round(f / fps, 3), None if y is None else round(y, 3)] for f, y in sorted(res.items())]
json.dump(out, open(f'work/capmap_{k}.json', 'w'))
ys = [c[1] for c in out if c[1] is not None]
h = np.histogram(ys, bins=np.arange(0, 1.01, 0.05))[0].tolist()
print(k, 'cues', len(out), 'found', len(ys), 'median', round(float(np.median(ys)), 3) if ys else None, 'hist', h)
