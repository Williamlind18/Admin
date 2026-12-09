import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
from cfg import *
for ad in sys.argv[1:]:
    t = timing(ad); Vo = t['Vo']
    ts = list(np.linspace(0.25, Vo - 0.1, 7)) + [Vo + 0.15, Vo + 0.6, t['O'] + 0.5]
    ims = []
    for x in ts:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{x:.3f}', '-i', f'{B}/out/{ad}.mp4', '-frames:v', '1', '-vf', 'scale=216:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        im = Image.open(__import__('io').BytesIO(r)).convert('RGB'); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 52, 14], fill=(0, 0, 0)); d.text((2, 1), f'{x:.2f}', fill=(255, 255, 0)); ims.append(im)
    w, h = ims[0].size; s = Image.new('RGB', (w * 5, h * 2))
    for i, im in enumerate(ims): s.paste(im, (w * (i % 5), h * (i // 5)))
    s.save(f'{B}/out/{ad}_open.jpg', quality=85); print(f'{B}/out/{ad}_open.jpg')
