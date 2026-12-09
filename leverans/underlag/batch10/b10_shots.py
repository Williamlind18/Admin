"""Cut each opening shot from its release, find the burned-in English text and remove it with LaMa.
usage: b10_shots.py [AD ...]   -> shots/<AD>_<j>.mp4 (source resolution and fps, text removed)"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cfg import *
SP = os.environ['SP']; SK = os.environ['SK']
LAMA = f'{SK}/lama_inpaint.py'; MODEL = f'{SP}/lama_model/big-lama.pt'
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')
    a, b = r[2].split('/'); return int(r[0]), int(r[1]), float(a) / float(b)

def frames(p, W, H):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

def pills(img, yc, W, H):
    y0, y1 = int((yc - 0.055) * H), int((yc + 0.055) * H)
    band = img[max(0, y0):min(H, y1)]
    out = []
    for thr in (215, 240):   # a strict pass too: a pill next to bright footage merges with it at 215
        wh = (band.min(2) > thr).astype(np.uint8)
        wh = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(wh)
        for i in range(1, n):
            x, y, w, h, a = st[i]
            if 0.016 * H <= h <= 0.06 * H and w >= 0.05 * W and a >= 0.5 * w * h:
                out.append([int(max(0, x - 8)), int(max(0, y0 + y - 7)), int(min(W, x + w + 8)), int(min(H, y0 + y + h + 7))])
    return out

def outline(img, yc, W, H):
    """white caption text with a black edge (no white pill): white next to black, grouped into lines"""
    y0, y1 = int((yc - 0.06) * H), int((yc + 0.06) * H)
    band = img[y0:y1].astype(np.int16)
    wh = (band.min(2) > 225).astype(np.uint8); bk = (band.max(2) < 70).astype(np.uint8)
    nearbk = cv2.dilate(bk, np.ones((5, 5), np.uint8)); nearwh = cv2.dilate(wh, np.ones((5, 5), np.uint8))
    txt = ((wh & nearbk) | (bk & nearwh)).astype(np.uint8)
    grp = cv2.dilate(txt, np.ones((9, 31), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(grp)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 0.015 * H <= h <= 0.07 * H and w >= 0.04 * W and txt[y:y + h, x:x + w].mean() > 0.12:
            out.append([int(max(0, x - 10)), int(max(0, y0 + y - 10)), int(min(W, x + w + 10)), int(min(H, y0 + y + h + 10))])
    return out

def statics(allf, t, yc, W, H):
    """caption pills that stay put while the footage pans under them"""
    y0, y1 = int((yc - 0.06) * H), int((yc + 0.06) * H)
    cur = allf[t][y0:y1].astype(np.int16); d = np.zeros(cur.shape[:2], np.int16)
    for k in (-4, -2, 2, 4):
        u = t + k
        if 0 <= u < len(allf): d = np.maximum(d, np.abs(cur - allf[u][y0:y1].astype(np.int16)).max(2))
    st = ((d < 10) & ((cur.min(2) > 215) | (cur.max(2) < 60))).astype(np.uint8)
    st = cv2.morphologyEx(st, cv2.MORPH_CLOSE, np.ones((7, 15), np.uint8))
    n, lab, s2, _ = cv2.connectedComponentsWithStats(st)
    out = []
    for i in range(1, n):
        x, y, w, h, a = s2[i]
        if 0.02 * H <= h <= 0.075 * H and w >= 0.06 * W and a >= 0.45 * w * h:
            out.append([int(max(0, x - 8)), int(max(0, y0 + y - 7)), int(min(W, x + w + 8)), int(min(H, y0 + y + h + 7))])
    return out

def gapfill(masks, nfr, W, big=0.25, maxgap=24, edge=12):
    """caption detectors drop out for a few frames (pill next to bright footage): bridge gaps between frames with a
    caption-sized box with the union of the two neighbours, and run on to the shot edge when it is close"""
    bigf = {f: [b for b in r if b[2] - b[0] >= big * W] for f, r in masks.items()}
    bigf = {f: v for f, v in bigf.items() if v}
    fs = sorted(bigf)
    def union(bs, pad=16):
        return [max(0, min(b[0] for b in bs) - pad), min(b[1] for b in bs), min(W, max(b[2] for b in bs) + pad), max(b[3] for b in bs)]
    add = {}
    for f0, f1 in zip(fs, fs[1:]):
        if 1 < f1 - f0 <= maxgap:
            u = union(bigf[f0] + bigf[f1])
            for g in range(f0 + 1, f1): add.setdefault(g, []).append(u)
    if fs and fs[0] <= edge:
        for g in range(0, fs[0]): add.setdefault(g, []).append(union(bigf[fs[0]]))
    if fs and nfr - 1 - fs[-1] <= edge:
        for g in range(fs[-1] + 1, nfr): add.setdefault(g, []).append(union(bigf[fs[-1]]))
    for g, r in add.items(): masks.setdefault(g, []).extend(r)
    return len(add)

def run(ad):
    for j, (src, a, b, sp) in enumerate(fit(ad)):
        out = f'{B}/shots/{ad}_{j}.mp4'
        if os.path.exists(out): continue
        tmp = f'{B}/shots/tmp_{ad}_{j}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', REL + src + '.mp4', '-t', f'{b - a:.3f}', '-an',
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', tmp], check=True)
        W, H, fps = probe(tmp)
        rules = TEXT.get(src, []) + EXTRA.get((src, round(a, 2)), [])
        masks = {}
        allf = list(frames(tmp, W, H)) if any(r[0] == 'static' for r in rules) else None
        for f, img in enumerate(allf if allf is not None else frames(tmp, W, H)):
            r = []
            for rule in rules:
                if rule[0] == 'pill': r += pills(img, rule[1], W, H)
                elif rule[0] == 'outline': r += outline(img, rule[1], W, H)
                elif rule[0] == 'static': r += statics(allf, f, rule[1], W, H)
                else:
                    _, x0, y0, x1, y1 = rule[:5]
                    if len(rule) == 7 and not rule[5] <= f <= rule[6]: continue
                    r.append([int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)])
            if r: masks[f] = r
        nfr = f + 1
        if any(r[0] in ('pill', 'outline') for r in rules): gapfill(masks, nfr, W)
        # hold each pill mask one frame before and after (fades)
        full = {}
        for f, r in masks.items():
            for g in (f - 1, f, f + 1):
                if 0 <= g < nfr: full.setdefault(g, []).extend(r)
        mj = f'{B}/shots/{ad}_{j}_masks.json'
        json.dump({str(k): v for k, v in full.items()}, open(mj, 'w'))
        print(ad, j, src, f'{a:.2f}-{b:.2f}', f'{W}x{H}@{fps:.2f}', 'frames', nfr, 'masked', len(full), flush=True)
        if full:
            subprocess.run(['python3', LAMA, tmp, mj, out, '--model', MODEL, '--crf', '12'], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.remove(tmp)
        else:
            os.rename(tmp, out)

if __name__ == '__main__':
    for ad in (sys.argv[1:] or list(ADS)): run(ad)
