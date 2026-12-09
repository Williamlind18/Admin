"""Rebuild a simple white end card with new texts in place: every text line keeps its centre and ink height.
Lines on white get dark text; lines inside dark boxes get the box refilled and white text.
usage: rebuild_card.py VIDEO T OUT.png "line1|line2|..."   (new lines in top-to-bottom order)"""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
src, t, out, new = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split("|")
b = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",t,"-i",src,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
fr = cv2.imdecode(np.frombuffer(b,np.uint8),1); H, W = fr.shape[:2]; g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
dark = (g < 120).astype(np.uint8)
# dark boxes: large dark components
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((5,5),np.uint8)))
boxes = [tuple(st[j][:4]) for j in range(1, n) if st[j][2] > 0.15*W and st[j][3] > 0.04*H and st[j][4] > 0.6*st[j][2]*st[j][3]]
img = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(img)
items = []
inbox = np.zeros_like(dark)
for (x, y, w, h) in boxes:
    inbox[y:y+h, x:x+w] = 1
    col = tuple(int(c) for c in np.median(fr[y+3:y+h-3, x+3:x+w-3].reshape(-1,3), 0)[::-1])
    inner = (g[y+4:y+h-4, x+4:x+w-4] > 160)
    rows = np.where(inner.any(1))[0]
    hh = rows[-1] - rows[0] + 1 if len(rows) else h * 0.4
    items.append(dict(cy=y + 4 + (rows[0] + rows[-1]) / 2 if len(rows) else y + h / 2, h=hh, color=(255,255,255), box=(x, y, w, h, col)))
txt = dark & (1 - inbox)
rows = np.where(txt.sum(1) > 0)[0]
bands, cur = [], []
for r in rows:
    if cur and r - cur[-1] > 6: bands.append(cur); cur = []
    cur.append(r)
if cur: bands.append(cur)
for bnd in bands:
    items.append(dict(cy=(bnd[0] + bnd[-1]) / 2, h=bnd[-1] - bnd[0] + 1, color=(0,0,0), box=None, band=(bnd[0], bnd[-1])))
items.sort(key=lambda it: it["cy"])
print("found", len(items), "lines; new", len(new))
for it, s in zip(items, new):
    if it["box"]:
        x, y, w, h, col = it["box"]; d.rounded_rectangle((x+2, y+2, x+w-3, y+h-3), int(0.12*h), fill=col)
    else:
        y0, y1 = it["band"]; d.rectangle((0, y0 - 4, W, y1 + 4), fill=(255,255,255))
    f100 = ImageFont.truetype(FONT, 100); hb = f100.getbbox("H"); ref = s if any(c.islower() for c in s) else "H"
    size = 100 * it["h"] / (f100.getbbox(ref)[3] - f100.getbbox(ref)[1])
    f = ImageFont.truetype(FONT, max(8, int(size)))
    l, tt, r, bt = f.getbbox(s); hH = f.getbbox("H")
    if it["box"]:
        while r - l > it["box"][2] * 0.9: size *= 0.95; f = ImageFont.truetype(FONT, int(size)); l, tt, r, bt = f.getbbox(s); hH = f.getbbox("H")
    yc = it["cy"] - ((bt + tt) / 2 if any(c.islower() for c in s) else (hH[1] + hH[3]) / 2)
    d.text((W / 2 - (l + r) / 2 if not it["box"] else it["box"][0] + it["box"][2] / 2 - (l + r) / 2, yc), s, font=f, fill=it["color"])
img.save(out); print(out)
