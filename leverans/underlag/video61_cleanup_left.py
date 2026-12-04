"""Remove the text Vmake left (T3 'THIS IS WHERE affresh...' 19.2-21.9 s, T4 'AND THIS IS ... UPROOT CYCLE' 21.9-25.6 s)
with static masks (text pixels present in most frames of the span) + cv2 TELEA inpaint. -> clean2.mp4"""
import sys, numpy as np, imageio_ffmpeg, cv2
src, out = sys.argv[1], sys.argv[2]
fps = 24000 / 1001; W, H = 720, 1280
spans = {'T3': ((19.15, 21.95), (19.4, 21.6), (0, 770, 720, 1010)),
         'T4': ((21.95, 25.6), (23.0, 25.2), (0, 200, 720, 440))}
frames = [np.frombuffer(f, np.uint8).reshape(H, W, 3).copy() for f in list(imageio_ffmpeg.read_frames(src, pix_fmt='rgb24'))[1:]]
print(len(frames), 'frames')
def textpix(img):
    a = img.astype(int)
    white = (a.min(axis=2) > 195) & ((a.max(axis=2) - a.min(axis=2)) < 60)
    cyan = (a[..., 1] > 160) & (a[..., 2] > 150) & (a[..., 0] < 150)
    glow = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 18) & (a[..., 1] > 90)
    return white | cyan | glow
masks = {}
for k, (use, stat, (x0, y0, x1, y1)) in spans.items():
    idx = [i for i in range(len(frames)) if stat[0] <= i / fps <= stat[1]]
    acc = np.zeros((H, W), np.float32)
    for i in idx:
        acc += textpix(frames[i])
    m = np.zeros((H, W), np.uint8)
    sub = (acc[y0:y1, x0:x1] / len(idx)) > 0.5
    m[y0:y1, x0:x1] = sub.astype(np.uint8) * 255
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    masks[k] = m
    cv2.imwrite(out.replace('.mp4', f'_mask_{k}.png'), m)
    print(k, 'mask px', int((m > 0).sum()))
wr = imageio_ffmpeg.write_frames(out, (W, H), fps=fps, codec='libx264', pix_fmt_in='rgb24', macro_block_size=1,
                                 output_params=['-crf', '12', '-preset', 'medium'])
wr.send(None); n = 0
for i, img in enumerate(frames):
    t = i / fps
    for k, (use, stat, box) in spans.items():
        if use[0] <= t <= use[1]:
            bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            inp = cv2.inpaint(bgr, masks[k], 9, cv2.INPAINT_TELEA)
            blur = cv2.GaussianBlur(inp, (0, 0), 9)
            fe = cv2.GaussianBlur(masks[k].astype(np.float32) / 255.0, (0, 0), 6)[..., None]
            bgr = (blur * fe + bgr * (1 - fe)).astype(np.uint8)
            img = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB); n += 1
    wr.send(np.ascontiguousarray(img))
wr.close(); print('inpainted', n)
