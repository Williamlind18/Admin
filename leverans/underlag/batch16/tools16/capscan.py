#!/usr/bin/python3
"""capscan.py SRC.mp4 [fps] -> tider där en inbränd textremsa (vit/svart platta med text) syns i bildens nedre halva.
Läser bandet 45–90 % av höjden med Tesseract, 2 bilder/s, och skriver träffar med text."""
import subprocess, sys, re, json, os
import numpy as np, pytesseract
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
p = sys.argv[1]; fps = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
W, H = 540, 432
pr = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={fps},crop=iw:ih*0.45:0:ih*0.45,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
n = len(pr) // (W * H); fr = np.frombuffer(pr, np.uint8)[:n * W * H].reshape(n, H, W)
def ocr(i):
    im = Image.fromarray(fr[i]).resize((W * 2, H * 2))
    d = pytesseract.image_to_data(im, lang='eng', config='--psm 11', output_type=pytesseract.Output.DICT)
    ws = [d['text'][k].strip() for k in range(len(d['text'])) if d['text'][k].strip() and float(d['conf'][k]) >= 80 and len(re.sub(r'[^A-Za-z]', '', d['text'][k])) >= 3]
    return i, ws
with ThreadPoolExecutor(2) as ex: res = list(ex.map(ocr, range(n)))
hits = [(i / fps, ' '.join(ws)) for i, ws in res if len(ws) >= 2]
json.dump(hits, open(os.path.splitext(p)[0] + '.capscan.json', 'w'))
print(os.path.basename(p), 'bilder', n, 'träffar', len(hits))
for t, w in hits: print(f'  {t:6.1f}  {w[:70]}')
