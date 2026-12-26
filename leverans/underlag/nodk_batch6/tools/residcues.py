"""Which Swedish SRT cues of KEY were NOT cleaned in the LaMa band (sv vs clean identical there) -> their capmap heights.
usage: residcues.py KEY CLEAN Y0 Y1"""
import sys, re, json, subprocess, numpy as np
k, clean, y0f, y1f = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
o = json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','json',f'sv/{k}.mp4'],capture_output=True,text=True).stdout)['streams'][0]
W0, H0 = o['width'], o['height']; fps = eval(o['r_frame_rate']); W, H = 270, int(round(H0 * 270 / W0))
def rd(p):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W*H)
        if len(b) < W*H: return
        yield np.frombuffer(b, np.uint8).reshape(H, W)
Y0, Y1 = int(y0f * H), int(y1f * H)
diff = [float(np.abs(a[Y0:Y1].astype(int) - b[Y0:Y1].astype(int)).mean()) for a, b in zip(rd(f'sv/{k}.mp4'), rd(clean))]
cues = []
for b in open(f'sv/{k}.srt', encoding='utf-8').read().strip().split('\n\n'):
    L = b.strip().split('\n'); g = [int(x) for x in re.findall(r'\d+', L[1])][:8]
    cues.append((g[0]*3600+g[1]*60+g[2]+g[3]/1000, g[4]*3600+g[5]*60+g[6]+g[7]/1000, ' '.join(L[2:])))
cm = json.load(open(f'work/capmap_{k}.json'))
res = []
for a, b, tx in cues:
    fr = range(int(a * fps) + 1, int(b * fps))
    d = [diff[f] for f in fr if f < len(diff)]
    frac = np.mean([x > 1.0 for x in d]) if d else 0
    ys = [y for t, y in cm if a <= t <= b and y is not None]
    res.append([a, b, round(float(frac), 2), round(float(np.median(ys)), 3) if ys else None, tx])
    if frac < 0.7: print(f"{a:7.2f}-{b:7.2f} cleaned {frac:.2f} capy {res[-1][3]}  {tx}")
json.dump(res, open(f'work/residcues_{k}.json', 'w'))
