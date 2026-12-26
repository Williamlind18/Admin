#!/usr/bin/env python3
"""v64 overlays for one language (720x1280, the text-free source's size):
 - ribbon 77.9-84.2: the Swedish ribbon area (Swedish frames, aligned to tf) with the ribbon text redrawn (KJØP/KØB),
   and for Danish the pill text FRI FRAGT;
 - alfa 43-46.6: the Swedish 'ALFA' line over tf's 'ALPHA' (tf keeps 'AMYLASE').
usage: v64_ov.py LANG"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
L = sys.argv[1]; W, H, FPS = 720, 1280, 24000 / 1001
S0 = "/tmp/claude-0/s/088234394265/scratchpad"
FI = f"{S0}/fonts_dl/Montserrat-Italic[wght].ttf"; FX = f"{S0}/fonts/Montserrat-ExtraBold.ttf"
def grab(p, f0, n, scale=False):
    vf = ["-vf", "scale=720:1280"] if scale else []
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",f"{(f0 + 0.01) / FPS:.4f}","-i",p,"-frames:v",str(n)] + vf + ["-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    out = []
    while True:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
    return out
def aligned(t0, t1, roi):
    f0 = int(round(t0 * FPS)); n = int(round((t1 - t0) * FPS)); P = 3
    SV = grab("sv/v64.mp4", f0 - P, n + 2 * P, True); TF = grab("tf/v64.mp4", f0, n)
    x0, y0, x1, y1 = roi; out = []
    for j, tfr in enumerate(TF):
        gt = cv2.cvtColor(cv2.resize(tfr, (180, 320)), cv2.COLOR_BGR2GRAY).astype(int); m = np.ones_like(gt, bool); m[y0 // 4:y1 // 4, :] = False
        best = min(range(j, min(len(SV), j + 2 * P + 1)), key=lambda i: np.abs(cv2.cvtColor(cv2.resize(SV[i], (180, 320)), cv2.COLOR_BGR2GRAY).astype(int) - gt)[m].mean())
        out.append((SV[best], tfr))
    return f0, out
def save_seq(name, f0, frames):
    d = f"ovl/{L}/ov/v64/{name}"; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    for i, im in enumerate(frames): cv2.imwrite(f"{d}/{i:04d}.png", im)
    sp = f"ovl/{L}/ov/v64/spec.json"; spec = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
    pat = f"ov/v64/{name}/%04d.png"; spec["items"] = [it for it in spec["items"] if it.get("pattern") != pat]
    spec["items"].append(dict(kind="seq", pattern=pat, n=len(frames), t0=round(f0 / FPS, 3), t1=round((f0 + len(frames)) / FPS, 3)))
    json.dump(spec, open(sp, "w"), indent=1)
def ifont(sz):
    f = ImageFont.truetype(FI, sz)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f
# ---- ribbon ----
RIB = {"no": ("KJØP 2 FÅ ", "40% RABATT", None), "da": ("KØB 2 FÅ ", "40% RABAT", "+ FRI FRAGT")}[L]
if RIB[2]:
    ref = grab("sv/v64.mp4", int(round(83.0 * FPS)), 1, True)[0]
    PILL = ref[322:389, 160:560].copy()                      # settled Swedish pill (template), in patch coordinates y-170
    TXO = (297 - 160, 338 - 322)                               # text box offset inside the pill
    tbx = PILL[TXO[1]:TXO[1] + 34, TXO[0]:TXO[0] + 232].copy()
    hsvt = cv2.cvtColor(tbx, cv2.COLOR_BGR2HSV); dkt = (hsvt[..., 2] < 140).astype(np.uint8) * 255
    col = tuple(int(v) for v in np.median(tbx[dkt > 0], 0)[::-1])
    tbx = cv2.inpaint(tbx, cv2.dilate(dkt, np.ones((3, 3), np.uint8)), 5, cv2.INPAINT_TELEA)
    s2 = 10
    while ImageFont.truetype(FX, s2).getbbox("FRI")[3] - ImageFont.truetype(FX, s2).getbbox("FRI")[1] < 26: s2 += 1
    f2 = ImageFont.truetype(FX, s2)
    while f2.getlength(RIB[2]) > 228: s2 -= 1; f2 = ImageFont.truetype(FX, s2)
    pil = Image.fromarray(cv2.cvtColor(tbx, cv2.COLOR_BGR2RGB)); d2 = ImageDraw.Draw(pil); hb2 = f2.getbbox("FRI")
    d2.text((2 - f2.getbbox("+")[0], 17 - (hb2[1] + hb2[3]) / 2), RIB[2], font=f2, fill=col)
    TXT = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)
roi = (0, 170, 720, 490); f0, pairs = aligned(77.85, 84.25, roi); frames = []
for sv, tf in pairs:
    x0, y0, x1, y1 = roi; patch = sv[y0:y1].copy()
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
    teal = ((hsv[..., 0] > 75) & (hsv[..., 0] < 105) & (hsv[..., 1] > 90) & (hsv[..., 2] < 110) & (hsv[..., 2] > 20)).astype(np.uint8)
    teal = cv2.morphologyEx(teal, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    nn, lab, st, _ = cv2.connectedComponentsWithStats(teal)
    img = np.zeros((H, W, 4), np.uint8)
    if nn > 1 and st[1:, 4].max() > 8000:
        j = 1 + np.argmax(st[1:, 4]); rib = (lab == j).astype(np.uint8)
        ff = rib.copy(); hm = np.zeros((rib.shape[0] + 2, rib.shape[1] + 2), np.uint8); cv2.floodFill(ff, hm, (0, 0), 1); rib = rib | (1 - ff)
        inner = cv2.erode(rib, np.ones((9, 9), np.uint8)).astype(bool)
        ink = inner & (hsv[..., 2] > 140)
        ys, xs = np.where(ink)
        if len(xs) > 200:
            ix0, iy0, ix1, iy1 = xs.min(), ys.min(), xs.max(), ys.max()
            # glyph height from the rows dense with ink (skip the Ö/Å marks)
            rows = np.where(ink.sum(1) > 0.15 * ink.sum(1).max())[0]; gy0, gy1 = rows.min(), rows.max()
            patch = cv2.inpaint(patch, cv2.dilate(ink.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)), 6, cv2.INPAINT_TELEA)
            cap = gy1 - gy0 + 1; sz = 20
            while True:
                f = ifont(sz); hb = f.getbbox("KJ2")
                if f.getbbox("H")[3] - f.getbbox("H")[1] >= cap or sz > 120: break
                sz += 1
            wtot = f.getlength(RIB[0]) + f.getlength(RIB[1]); maxw = (ix1 - ix0) * 1.03
            if wtot > maxw:
                sz = int(sz * maxw / wtot); f = ifont(sz); wtot = f.getlength(RIB[0]) + f.getlength(RIB[1])
            lay = Image.new("RGBA", (int(wtot + 40), int(sz * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            hb = f.getbbox("H"); ty = lay.height / 2 - (hb[1] + hb[3]) / 2
            d.text((20, ty), RIB[0], font=f, fill=(255, 255, 255, 255)); d.text((20 + f.getlength(RIB[0]), ty), RIB[1], font=f, fill=(250, 226, 40, 255))
            lay = lay.rotate(2.3, resample=Image.BICUBIC, expand=True)
            cx, cy = (ix0 + ix1) / 2, (gy0 + gy1) / 2
            pil = Image.fromarray(cv2.cvtColor(patch, cv2.COLOR_BGR2RGB)).convert("RGBA")
            pil.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
            patch = cv2.cvtColor(np.asarray(pil.convert("RGB")), cv2.COLOR_RGB2BGR)
        # Danish pill text: light pill under the ribbon, dark text right of the truck icon
        if RIB[2]:
            sc_best = None
            for sc in np.arange(0.55, 1.08, 0.03):
                tw, th = int(PILL.shape[1] * sc), int(PILL.shape[0] * sc)
                if tw < 40: continue
                r = cv2.matchTemplate(patch, cv2.resize(PILL, (tw, th)), cv2.TM_CCOEFF_NORMED)
                _, mv, _, loc = cv2.minMaxLoc(r)
                if sc_best is None or mv > sc_best[0]: sc_best = (mv, sc, loc)
            if sc_best and sc_best[0] > 0.6:
                mv, sc, (lx, ly) = sc_best
                tb = cv2.resize(TXT, (max(1, int(TXT.shape[1] * sc)), max(1, int(TXT.shape[0] * sc))), interpolation=cv2.INTER_AREA)
                ox, oy = lx + int(TXO[0] * sc), ly + int(TXO[1] * sc)
                hh, ww = tb.shape[:2]
                if 0 <= oy and oy + hh <= patch.shape[0] and 0 <= ox and ox + ww <= patch.shape[1]: patch[oy:oy + hh, ox:ox + ww] = tb
    img[y0:y1, :, :3] = patch; img[y0:y1, :, 3] = 255
    frames.append(img)
save_seq("ribbon", f0, frames); print(L, "ribbon frames", len(frames))
# ---- ALFA line over tf's ALPHA ----
f0, pairs = aligned(43.0, 46.7, (0, 540, 720, 640)); frames = []
for sv, tf in pairs:
    d = np.abs(sv.astype(int) - tf.astype(int)).max(2) > 45
    band = np.zeros_like(d); band[540:628] = True
    img = np.zeros((H, W, 4), np.uint8)
    if (d & band).sum() > 300:
        ys, xs = np.where(d & band); r0, r1 = max(540, ys.min() - 6), min(632, ys.max() + 6)
        img[r0:r1, :, :3] = sv[r0:r1]; img[r0:r1, :, 3] = 255
    frames.append(img)
save_seq("alfa", f0, frames); print(L, "alfa frames", len(frames))
