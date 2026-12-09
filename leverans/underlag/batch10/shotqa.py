import sys, glob, subprocess, os, numpy as np
from PIL import Image, ImageDraw
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pat = sys.argv[1]; out = sys.argv[2]
fs = sorted(f for f in glob.glob(f'{B}/shots/{pat}.mp4') if '_masks' not in f and 'tmp' not in os.path.basename(f) and 'rm' not in os.path.basename(f))
rows = []
for f in fs:
    o = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
    if not o.isdigit(): print('skip', f); continue
    n = int(o)
    idx = [0, n // 3, 2 * n // 3, n - 1]
    sel = '+'.join(f'eq(n\\,{i})' for i in idx)
    tmp = f'{B}/chk/_qa.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'select={sel},scale=200:-2,tile=4x1', '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 120, 16], fill=(0, 0, 0)); d.text((3, 2), os.path.basename(f)[:-4], fill=(255, 255, 0))
    rows.append(im)
w = max(r.width for r in rows); h = sum(r.height for r in rows)
s = Image.new('RGB', (w, h)); y = 0
for r in rows: s.paste(r, (0, y)); y += r.height
s.save(out, quality=82); print(out, len(rows), s.size)
