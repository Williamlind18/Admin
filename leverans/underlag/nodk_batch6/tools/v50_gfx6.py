"""NO/DA graphics for video50 on clean/v50_b.mp4 (the Swedish delivery with its captions removed):
 - 455-539: the Swedish SYRE-/BLEKMEDEL title is plated away (same plate as the Swedish build) and the new title drawn
   with the same motion and glow;
 - enzyme labels: the original's AMYLASE/PROTEASE/LIPASE (already the NO/DA words) patched in from rel/video50.mp4;
 - cyan pills 2360-2445: new pills over the Swedish ones, with the Swedish pills' wipe rows.
usage: v50_gfx6.py LANG OUT.mp4   (cwd nodk6)"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import importlib.util
L, out_path = sys.argv[1], sys.argv[2]
W, H, N = 720, 1280, 2839
T = {"no": dict(w1="OKSYGEN-", w2="BLEKEMIDDEL", ptop="KJØP 2 FÅ 2 GRATIS", pbot="+ FRI FRAKT"),
     "da": dict(w1="ILT-", w2="BLEGEMIDDEL", ptop="KØB 2 FÅ 2 GRATIS", pbot="+ FRI FRAGT")}[L]
OX0, OX1 = 455, 539
def ox_top(f):
    if f <= 486: return 558
    if f >= 504: return 344
    return int(558 + (344 - 558) * (f - 486) / (504 - 486))
def ox_text_layer(word1, word2, wmax=520, hmax=163):
    k = 2; f = font('mont_i', 60 * k, 800)
    l1 = text_layer(word1, f, fill=(214, 230, 255, 255), pad=10); l2 = text_layer(word2, f, fill=(214, 230, 255, 255), pad=10)
    b1, b2 = ink_bbox(l1), ink_bbox(l2); gap = 10 * k
    wl = max(b1[2] - b1[0], b2[2] - b2[0]); hl = (b1[3] - b1[1]) + gap + (b2[3] - b2[1])
    s = min(wmax * k / wl, hmax * k / hl)
    lay = Image.new('RGBA', (int(wl) + 40, int(hl) + 40), (0, 0, 0, 0))
    lay.alpha_composite(l1.crop(b1), (int((lay.width - (b1[2] - b1[0])) / 2), 20))
    lay.alpha_composite(l2.crop(b2), (int((lay.width - (b2[2] - b2[0])) / 2), 20 + (b1[3] - b1[1]) + gap))
    lay = lay.resize((int(lay.width * s / k), int(lay.height * s / k)), Image.LANCZOS)
    g, m = glow(lay, 14, (110, 170, 255), 1.3); g2, m2 = glow(lay, 4, (170, 210, 255), 0.9)
    out = Image.new('RGBA', g.size, (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(g2, (m - m2, m - m2)); out.alpha_composite(lay, (m, m))
    x0, y0 = m + 20 * s / k, m + 20 * s / k
    return out, (x0, y0, x0 + wl * s / k, y0 + hl * s / k)
import random
rnd = random.Random(3); LET = 'ABCDEFGHIJKLMNOPRSTUVYZÆØÅ'
OXL, OXB = ox_text_layer(T["w1"], T["w2"])
def ox_scramble(f):
    if f >= 462: return OXL, OXB
    def scr(w, i0): return ''.join(c if (c == '-' or f >= 459 + (i0 + i) * 0.35) else rnd.choice(LET) for i, c in enumerate(w))
    return ox_text_layer(scr(T["w1"], 0), scr(T["w2"], 2))
CYAN = (20, 227, 214)
def pill_layer(txt, cap=28, h=62, padx=22):
    f = font('lib_b', 40); f = font('lib_b', 40 * cap / cap_height(f))
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); bb = d.textbbox((0, 0), txt, font=f); hb = d.textbbox((0, 0), 'H', font=f)
    w = int(bb[2] - bb[0] + 2 * padx); im = Image.new('RGBA', (w, h), CYAN + (255,))
    ImageDraw.Draw(im).text((padx - bb[0], (h - (hb[3] - hb[1])) / 2 - hb[1]), txt, font=f, fill=(255, 255, 255, 255))
    return im
PTOP, PBOT = pill_layer(T["ptop"]), pill_layer(T["pbot"])
def draw_pill(img, lay, cx, ytop, ylo, yhi):
    x = int(round(cx - lay.width / 2)); a = np.asarray(lay).copy()
    rows = np.arange(lay.height)[:, None] + ytop
    a[:, :, 3] = np.where((rows >= ylo) & (rows <= yhi), a[:, :, 3], 0)
    composite(img, Image.fromarray(a), x, ytop)
def cyan_rows(img, y0, y1):
    reg = img[y0:y1].astype(int)
    m = (np.abs(reg[..., 0] - CYAN[0]) < 40) & (np.abs(reg[..., 1] - CYAN[1]) < 40) & (np.abs(reg[..., 2] - CYAN[2]) < 40)
    rows = np.where(m.sum(1) > 60)[0]
    return (y0 + rows.min(), y0 + rows.max()) if len(rows) else None
ENZ = [(1500, 1558), (1619, 1727), (1744, 1846)]
EY0, EY1, EX0, EX1 = 728, 800, 90, 630
fm = np.zeros((EY1 - EY0, EX1 - EX0), np.float32); fm[6:-6, 6:-6] = 1; fm = cv2.GaussianBlur(fm, (0, 0), 3)[..., None]
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'clean/v50_b.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
rel = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'rel/video50.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '2997/125', '-i', '-',
                       '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out_path], stdin=subprocess.PIPE)
f = 0
while True:
    b = dec.stdout.read(W * H * 3); r = rel.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    if OX0 <= f <= OX1 and f >= 456:
        top = ox_top(f); m = np.zeros((H, W), np.uint8)
        m[max(0, top - 50):top + 163 + 24, 40:680] = 1
        if f <= 459: m[max(0, top - 50):top + 163 + 24, 0:720] = 1
        small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA); ms = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
        fill = cv2.GaussianBlur(cv2.inpaint(small, ms * 255, 9, cv2.INPAINT_TELEA), (0, 0), 6)
        fill = cv2.resize(fill, (W, H), interpolation=cv2.INTER_CUBIC); mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)[..., None]
        img = (fill * mf + img * (1 - mf)).astype(np.uint8)
        lay, (bx0, by0, bx1, by1) = ox_scramble(f); cx, cy = 367, top + 81.5
        dx = {456: -330, 457: -260, 458: -90, 459: -20}.get(f, 0)
        if dx:
            arr = cv2.blur(np.asarray(lay).astype(np.float32), (abs(dx) // 6 + 1, 1)); lay = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        composite(img, lay, cx - (bx0 + bx1) / 2 + dx, cy - (by0 + by1) / 2, 1.0 if f >= 458 else (0.6 if f == 457 else 0.35))
    if len(r) == W * H * 3 and any(a <= f <= c for a, c in ENZ):
        rr = np.frombuffer(r, np.uint8).reshape(H, W, 3)
        img[EY0:EY1, EX0:EX1] = (rr[EY0:EY1, EX0:EX1] * fm + img[EY0:EY1, EX0:EX1] * (1 - fm)).astype(np.uint8)
    if 2355 <= f <= 2450:
        for lay, ytop, band in ((PTOP, 238, (200, 330)), (PBOT, 818, (780, 910))):
            rw = cyan_rows(img, *band)
            if rw: draw_pill(img, lay, 359.5, ytop, rw[0] + 2, rw[1] - 2)
    enc.stdin.write(img.tobytes()); f += 1
enc.stdin.close(); enc.wait(); print('frames', f)
