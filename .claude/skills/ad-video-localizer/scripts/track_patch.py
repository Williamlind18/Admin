#!/usr/bin/env python3
"""Track a flat on-screen element (a phone screen recording, a Facebook post, a card) through a clip.

SIFT features inside RECTS of the reference frame are matched (FLANN, ratio 0.72) to every frame of
[t0, t1) and fitted with RANSAC. Writes {frame_index: {"H": 3x3 or null, "inl": inliers}} in source pixel
coordinates. Use "model": "sim" (rotation + uniform scale + shift) for scrolling or zooming screen
recordings: a full homography flips or skews in fast zooms (video 73). Keep RECTS off anything that moves
on its own (a video playing inside the post, burned-in captions).

Usage (one JSON argument):
  track_patch.py '{"src":"src.mp4","ref":122.7,"t0":121.8,"t1":124.1,
                   "rects":[[100,225,620,398]],"out":"H_post.json","model":"sim"}'
Then warp a patch drawn on the reference frame with H (premultiply its alpha before warping, or the box
edges get a dark fringe), drop frames whose transform jumps away from both neighbours, interpolate short
gaps and hold the last good transform over a static zoom. Video 73's compose.py did that; see lessons.md.
W and H below are the source size (720x1280); change them for other sources.
"""
import json, subprocess, sys
import numpy as np, cv2, imageio_ffmpeg

def track(src, ref_t, t0, t1, rects, out, min_inl=20, fps=30.0, model='homography'):
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    W, H = 720, 1280
    def frames(a, b):
        p = subprocess.Popen([ff, '-nostdin', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b-a:.3f}', '-i', src,
                              '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
        while True:
            buf = p.stdout.read(W * H)
            if len(buf) < W * H: break
            yield np.frombuffer(buf, np.uint8).reshape(H, W)
    ref = next(frames(ref_t, ref_t + 0.05))
    mask = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in rects: mask[y0:y1, x0:x1] = 255
    sift = cv2.SIFT_create(nfeatures=4000)
    kr, dr = sift.detectAndCompute(ref, mask)
    fl = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=60))
    res = {}
    n0 = int(round(t0 * fps))
    for k, f in enumerate(frames(t0, t1)):
        fi = n0 + k
        kf, df = sift.detectAndCompute(f, None)
        Hm, inl = None, 0
        if df is not None and len(kf) > 10:
            m = fl.knnMatch(dr, df, k=2)
            good = [a for a, b in (x for x in m if len(x) == 2) if a.distance < 0.72 * b.distance]
            if len(good) >= 12:
                A = np.float32([kr[g.queryIdx].pt for g in good]); B = np.float32([kf[g.trainIdx].pt for g in good])
                if model == 'sim':
                    M, msk = cv2.estimateAffinePartial2D(A, B, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=4000)
                    Hm = np.vstack([M, [0, 0, 1]]) if M is not None else None
                else:
                    Hm, msk = cv2.findHomography(A, B, cv2.RANSAC, 3.0)
                inl = int(msk.sum()) if msk is not None else 0
        if Hm is not None and inl >= min_inl:
            res[fi] = {'H': Hm.tolist(), 'inl': inl}
        else:
            res[fi] = {'H': None, 'inl': inl}
    json.dump(res, open(out, 'w'))
    ok = sum(1 for v in res.values() if v['H'])
    print(f'{out}: {ok}/{len(res)} frames tracked')

if __name__ == '__main__':
    a = json.loads(sys.argv[1])
    track(a['src'], a['ref'], a['t0'], a['t1'], a['rects'], a['out'], a.get('min_inl', 20), model=a.get('model', 'homography'))
