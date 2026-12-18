"""Remove thin white pill edges left just outside the LaMa rects (cv2 TELEA on the edge pixels).
usage: streakfix5.py SRC MASKS.json OUT.mp4"""
import json, subprocess, sys, numpy as np, cv2
src, mk, out = sys.argv[1:4]
M = {int(k): v for k, v in json.load(open(mk)).items()}
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H, fr = o['width'], o['height'], o['r_frame_rate']
dec = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', fr, '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
i = 0; fixed = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    if i in M:
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); m = np.zeros((H, W), np.uint8)
        for x0, y0, x1, y1 in M[i]:
            if y1 - y0 > 70: continue
            xa, xb = max(0, x0 - 4), min(W, x1 + 4)
            for ya, yb, ra, rb in ((y1 - 4, y1 + 12, y1 + 14, y1 + 24), (y0 - 12, y0 + 4, y0 - 24, y0 - 14)):
                ya, yb, ra, rb = max(0, ya), min(H, yb), max(0, ra), min(H, rb)
                if yb <= ya or rb <= ra: continue
                rows = g[ya:yb, xa:xb].astype(int).mean(1); ref = g[ra:rb, xa:xb].astype(int).mean()
                hot = np.where(rows > ref + 12)[0]
                if len(hot):
                    m[ya + max(0, hot.min() - 2):ya + min(yb - ya, hot.max() + 3), xa:xb] = 1
        if m.any():
            m = cv2.dilate(m, np.ones((5, 5), np.uint8))
            img = cv2.inpaint(np.ascontiguousarray(img), m * 255, 4, cv2.INPAINT_TELEA); fixed += 1
    enc.stdin.write(np.ascontiguousarray(img).tobytes()); i += 1
enc.stdin.close(); enc.wait(); print('frames', i, 'fixed', fixed)
