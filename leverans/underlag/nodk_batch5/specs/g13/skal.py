import cv2, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = '/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf'
fps = 1199 / 50; W, H = 720, 1280
def frame(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{f / fps:.4f}', '-i', 'sv/13_b8c3.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3)
for n, mid in ((1, 158), (2, 648), (3, 1182)):
    im = frame(mid); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = g > 235; m[900:] = False; m[:300] = False
    ys, xs = np.where(m); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    col = np.median(im[200:260, 40:120].reshape(-1, 3), 0).astype(int)
    # cap height of 'S' ~ height of the digit (no accent): take rows of the right-most 30 px (the digit)
    dig = m[:, x1 - 22:x1]; dy = np.where(dig.any(1))[0]; cap = dy[-1] - dy[0] + 1; cy = (dy[0] + dy[-1]) / 2
    print(n, 'bbox', x0, y0, x1, y1, 'col', col, 'cap', cap, 'cy', cy)
    for lang, word in (('no', 'Grunn'), ('da', 'Grund')):
        f = ImageFont.truetype(FONT, 100); l, t, r, b = f.getbbox('1'); sz = 100 * cap / (b - t); f = ImageFont.truetype(FONT, int(round(sz)))
        txt = f'{word} {n}'; l, t, r, b = f.getbbox(txt); l1, t1, r1, b1 = f.getbbox('1')
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), fill=(int(col[2]), int(col[1]), int(col[0]), 255))
        x = W / 2 - (l + r) / 2; y = cy - (t1 + b1) / 2
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 2, y + 3), txt, font=f, fill=(40, 70, 80, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(1.2))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(sh); ImageDraw.Draw(lay).text((x, y), txt, font=f, fill=(255, 255, 255, 255))
        # keep the text inside the blue patch
        rw = max(x1 + 14, int(x + r + 8)) ; lw = min(x0 - 14, int(x + l - 8))
        d.rectangle((lw, y0 - 14, rw, y1 + 14), fill=(int(col[2]), int(col[1]), int(col[0]), 255))
        img.alpha_composite(lay); img.save(f'g13/skal{n}_{lang}.png')
