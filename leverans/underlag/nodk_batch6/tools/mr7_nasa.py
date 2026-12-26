#!/usr/bin/env python3
"""mr7tvatt 143.95-147.0 s: the NASA article header in NO/DA, tracked with ECC. usage: mr7_nasa.py LANG OUT.mp4"""
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
LANG, OUT = sys.argv[1], sys.argv[2]
W, H = 720, 1280; F0, F1, FR = 4070, 4163, 4118; ANG = -3.6; S = 3
MB = "/tmp/claude-0/s/088234394265/scratchpad/fonts2/Montserrat-Bold.ttf"
IT = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
RB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
TX = {"no": ("TEKNISK PUBLIKASJON", "NASA-forskning: Spesialenzymer bryter ned", "biologisk belegg på molekylnivå",
             "Ny enzymteknologi angriper protein, fett og organiske rester – ved kilden."),
      "da": ("TEKNISK PUBLIKATION", "NASA-forskning: Specialenzymer nedbryder", "biologisk belægning på molekyleniveau",
             "Ny enzymteknologi angriber protein, fedt og organiske rester – ved kilden.")}[LANG]
def fit(path, text, width):
    return 100 * width / ImageFont.truetype(path, 100).getlength(text)
def rd(p, a, n):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"select=between(n\\,{a}\\,{a+n-1})","-vsync","0","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
tpl = cv2.imread("mr7w/sv_nasa.png"); desk = cv2.imread("mr7w/nasa_deskew.png")
Md = cv2.getRotationMatrix2D((360, 160), ANG, 1.0); Mi = cv2.invertAffineTransform(Md)
bg = tuple(int(v) for v in np.median(desk[100:190, 600:700].reshape(-1, 3), 0)[::-1])
im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
from PIL import ImageFilter
lay = Image.new("L", (W * S, H * S), 0); ImageDraw.Draw(lay).rectangle((22 * S, 96 * S, 600 * S, 191 * S), fill=255)
lay = lay.filter(ImageFilter.GaussianBlur(4 * S)); im = Image.new("RGBA", (W * S, H * S), bg + (0,)); im.putalpha(lay); d = ImageDraw.Draw(im)
s0 = fit(RB, "TEKNISK PUBLIKATION", 90); s1 = fit(MB, "NASA-forskning: Specialenzymer bryter ner", 522)
s3 = fit(IT, "Ny enzymteknik angriper protein, fett och organiska rester – vid källan.", 382)
d.text((37 * S, 109 * S), TX[0], font=ImageFont.truetype(RB, int(s0 * S)), fill=(95, 99, 104, 255), anchor="ls")
for k, (t, base) in enumerate([(TX[1], 134), (TX[2], 160)]):
    sz = s1
    while ImageFont.truetype(MB, 100).getlength(t) * sz / 100 > 560: sz *= 0.98
    d.text((34 * S, base * S), t, font=ImageFont.truetype(MB, int(sz * S)), fill=(26, 28, 36, 255), anchor="ls")
d.text((30 * S, 182 * S), TX[3], font=ImageFont.truetype(IT, int(s3 * S)), fill=(75, 78, 84, 255), anchor="ls")
patch = np.array(im)
# deskewed 3x -> template 1x
D = np.array([[1 / S, 0, 0], [0, 1 / S, 0], [0, 0, 1]], np.float32)
Mi3 = np.vstack([Mi, [0, 0, 1]]).astype(np.float32) @ D
tg = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
mask = np.zeros((H, W), np.uint8); mask[200:910] = 255
frames = list(rd("sv/mr7tvatt.mp4", F0, F1 - F0)); G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
warps = {}
for direction in (1, -1):
    w = np.eye(2, 3, dtype=np.float32); i = FR - F0
    while 0 <= i < len(G):
        try:
            cc, w2 = cv2.findTransformECC(tg, G[i], w.copy(), cv2.MOTION_AFFINE, crit, mask, 5)
        except cv2.error: cc = 0
        if cc > 0.6: w = w2; warps[i] = w.copy()
        else: break
        i += direction
print("tracked", len(warps), "of", len(G), "range", min(warps), max(warps))
enc = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","1500/53","-i","-",
                        "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv420p",OUT], stdin=subprocess.PIPE)
for i, cl in enumerate(rd("clean/mr7tvatt_clean.mp4", F0, F1 - F0)):
    fr = cl.copy()
    if i in warps:
        Mt = (np.vstack([warps[i], [0, 0, 1]]) @ Mi3)[:2]
        wp = cv2.warpAffine(patch, Mt, (W, H), flags=cv2.INTER_AREA)
        a = wp[:, :, 3:4].astype(np.float32) / 255
        fr = (fr * (1 - a) + wp[:, :, 2::-1] * a).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print("written", OUT)
