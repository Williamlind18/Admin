"""Remove the original's English graphic text (not the captions) from video70 with LaMa -> text-free footage.
Elements: enzyme titles, '2 MILLION PET HOMES'/'THIS YEAR ALONE', message-bubble text (bubble kept, emptied),
offer titles, and the end card's headline and SHOP NOW pill. Usage: video70_degfx.py IN.mp4 OUT.mp4 [--frames a,b --png]"""
import argparse, subprocess, sys
import cv2, numpy as np, torch
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--only', default=''); ap.add_argument('--crf', default='14')
a = ap.parse_args()
W, H, FPS = 720, 1280, '30'
ONLY = {int(x) for x in a.only.split(',') if x}
torch.set_num_threads(2)
LAMA = torch.jit.load('../lama/big-lama.pt', map_location='cpu').eval()


def lama(img, mask):
    ys, xs = np.nonzero(mask)
    if not len(ys): return img
    c0 = max(0, (ys.min() - 64) // 8 * 8); c1 = min(H, ((ys.max() + 64 + 7) // 8) * 8)
    d0 = max(0, (xs.min() - 96) // 8 * 8); d1 = min(W, ((xs.max() + 96 + 7) // 8) * 8)
    crop = img[c0:c1, d0:d1]; m = mask[c0:c1, d0:d1].astype(np.float32)
    with torch.no_grad():
        out = LAMA(torch.from_numpy(crop).permute(2, 0, 1)[None].float() / 255, torch.from_numpy(m)[None, None])
    out = out[0].permute(1, 2, 0).clamp(0, 1).numpy()[:crop.shape[0], :crop.shape[1]] * 255
    res = img.copy(); res[c0:c1, d0:d1] = (out * m[..., None] + crop * (1 - m[..., None])).astype(np.uint8)
    return res


RECTS = [  # (first frame, last frame, [rects])
    (5770, 6103, [(50, 552, 675, 662)]),        # ALPHA AMYLASE / PROTEASE / LIPASE + their subtitles
    (8455, 8543, [(80, 800, 645, 912)], 3.5),   # 2 MILLION PET HOMES MADE THE SWITCH (blurred: LaMa redraws the pack's letters)
    (8544, 8571, [(80, 800, 645, 912)]),        # THIS YEAR ALONE
    (9085, 9132, [(110, 230, 615, 390)]),       # BUY 2 GET 2 FREE DEAL
    (9165, 9224, [(70, 280, 655, 440)]),        # FOR JUST $9.99 A BOX
    (9257, 9300, [(50, 566, 675, 700)]),        # 30-DAY MONEY-BACK GUARANTEE
    (9302, 9349, [(50, 240, 675, 394)]),        # DOESN'T WORK? SEND IT BACK.
]
BUBBLE = (9003, 9050)
END0 = 9786
END_STATIC = 9915
END_RECTS = [(100, 200, 630, 392), (140, 930, 580, 1030)]   # end card headline + SHOP NOW pill


def bubble_clear(img):
    """Empty the white message bubble: find it (bright region right of the photo) and paint its text white."""
    reg = img[790:915, 300:660]
    white = (reg.min(2) > 225).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8)
    if n < 2: return img
    k = 1 + int(np.argmax(st[1:, 4]))
    x, y, w, h = st[k][:4]
    inner = img[790 + y + 6:790 + y + h - 6, 300 + x + 8:300 + x + w - 8]
    col = np.median(reg[lab == k], axis=0)
    inner[:] = col
    return img


end_clean = None
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.inp, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = None if ONLY else subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS, '-i', '-',
                                          '-c:v', 'libx264', '-crf', a.crf, '-preset', 'medium', '-pix_fmt', 'yuv420p', a.out], stdin=subprocess.PIPE)
n = W * H * 3; f = 0
while True:
    b = p.stdout.read(n)
    if len(b) < n: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    if ONLY and f not in ONLY:
        f += 1
        if f > max(ONLY): break
        continue
    for f0, f1, rects, *blur in RECTS:
        if f0 <= f <= f1:
            m = np.zeros((H, W), bool)
            for x0, y0, x1, y1 in rects: m[y0:y1, x0:x1] = True
            img = lama(img, m)
            if blur:   # soften letter-like texture LaMa invents; our Swedish text covers this area anyway
                soft = cv2.GaussianBlur(img, (0, 0), blur[0])
                fm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6)[..., None]
                img = (soft * fm + img * (1 - fm)).astype(np.uint8)
    if BUBBLE[0] <= f <= BUBBLE[1]:
        img = bubble_clear(img)
    if f >= END0:
        # the end shot keeps zooming in until ~9910 and is static after that: clean every moving frame, then reuse one
        if f < END_STATIC or end_clean is None:
            m = np.zeros((H, W), bool)
            for x0, y0, x1, y1 in END_RECTS: m[y0:y1, x0:x1] = True
            cl = lama(img, m)
            if f >= END_STATIC: end_clean = cl
            img = cl
        else:
            img = end_clean.copy()
    if ONLY:
        cv2.imwrite(f'degfx_{f}.png', img[:, :, ::-1])
    else:
        enc.stdin.write(img.tobytes())
    f += 1
    if f % 1000 == 0: print('frame', f, flush=True)
p.stdout.close(); p.terminate(); p.wait()
if enc: enc.stdin.close(); enc.wait()
print('done', f)
