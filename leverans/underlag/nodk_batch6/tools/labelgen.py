#!/usr/bin/env python3
"""Rebuild styled headline labels (gradient/glow/shadow text over footage) in NO/DA, frame by frame.
The Swedish label of each frame = diff between SV (with label) and CLEAN (label inpainted); its mask gives presence (alpha),
centre, size and angle; the reference frame (largest mask) gives the line layout. Writes full-frame RGBA PNG sequences and
ovl/LANG/ov/KEY/spec.json items for overlay_bake.py.
usage: labelgen.py SPEC.json LANG   (run in nodk6; SPEC: {key, sv, clean, fps, labels:[{name,f0,f1,rect,lines:[...]}]})"""
import sys, json, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
spec = json.load(open(sys.argv[1])); LANG = sys.argv[2]
FB = "/tmp/claude-0/s/088234394265/scratchpad/fonts2/Montserrat-Black.ttf"
FX = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",spec["sv"]],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]
def rd(p, a, n):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"select=between(n\\,{a}\\,{a+n-1})","-vsync","0","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b = pr.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
def ink(fontp, text, size=200):
    l, t, r, b = ImageFont.truetype(fontp, size).getbbox(text, anchor="ls"); return r - l, -t, b   # width, ascent above baseline, descent
def render_block(lines, layout, maxw):
    """lines: spec lines; layout: [(band_cy, band_h)] relative; returns RGBA PIL image (unrotated, centred at block centre)"""
    pad = 60
    items = []
    for L, (cy, hh) in zip(lines, layout):
        t = L[LANG]; fp = FB if L.get("font", "black") == "black" else FX
        w100, a100, d100 = ink(fp, L["sv"].upper() if L.get("upper") else L["sv"], 100)
        size = 100 * hh / max(1, (a100 if not any(c in "gjpqy" for c in L["sv"]) else a100 + d100))
        w, a, dd = ink(fp, t, size)
        items.append([t, fp, size, cy, w, a])
    for i in items:      # each line shrinks on its own to fit
        scale = min(1.0, maxw / i[4]); i[2] *= scale; i[4] *= scale; i[5] *= scale
    bw = int(max(i[4] for i in items) + 2 * pad); top = min(i[3] - i[5] for i in items); bot = max(i[3] + i[5] for i in items)
    bh = int(bot - top + 2 * pad + 40)
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    for (t, fp, size, cy, w, a), L in zip(items, lines):
        f = ImageFont.truetype(fp, max(6, int(round(size))))
        x = bw / 2; base = pad + (cy - top) + a / 2 * 0 + a * 0.5   # baseline so that the caps are centred on cy
        m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).text((x, base), t, font=f, fill=255, anchor="ms")
        if L.get("italic"):
            k = L["italic"]; m = Image.fromarray(cv2.warpAffine(np.array(m), np.float32([[1, -k, k * base], [0, 1, 0]]), (bw, bh)))
        if L.get("shadow", True):
            sh = m.filter(ImageFilter.GaussianBlur(max(2, size * 0.06))); sh = Image.fromarray((np.array(sh) * 0.75).astype(np.uint8))
            lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); lay.putalpha(sh)
            img.alpha_composite(lay, (int(size * 0.03), int(size * 0.05)))
        if L.get("glow"):
            g = m.filter(ImageFilter.GaussianBlur(max(3, size * 0.12))); g = Image.fromarray(np.clip(np.array(g) * 1.3, 0, 255).astype(np.uint8))
            lay = Image.new("RGBA", (bw, bh), tuple(L["glow"]) + (0,)); lay.putalpha(g); img.alpha_composite(lay)
        top_c, bot_c = L["fill"][0], L["fill"][-1]
        grad = np.zeros((bh, bw, 3), np.float32); y0, y1 = base - size * 0.75, base
        tt = np.clip((np.arange(bh) - y0) / max(1, y1 - y0), 0, 1)[:, None]
        grad[:] = (np.array(top_c) * (1 - tt) + np.array(bot_c) * tt)[:, None, :]
        lay = Image.fromarray(grad.astype(np.uint8)).convert("RGBA"); lay.putalpha(m); img.alpha_composite(lay)
    return img
key = spec["key"]; outdir = f"ovl/{LANG}/ov/{key}"; os.makedirs(outdir, exist_ok=True)
sp_path = f"{outdir}/spec.json"; sp = json.load(open(sp_path)) if os.path.exists(sp_path) else {"items": []}
for lab in spec["labels"]:
    f0, f1 = lab["f0"], lab["f1"]; x0, y0, x1, y1 = lab["rect"]; n = f1 - f0 + 1
    masks = []
    for s, c in zip(rd(spec["sv"], f0, n), rd(spec["clean"], f0, n)):
        d = (np.abs(s[y0:y1, x0:x1].astype(int) - c[y0:y1, x0:x1].astype(int)).max(2) > lab.get("thr", 45)).astype(np.uint8)
        d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); masks.append(d)
    areas = [int(m.sum()) for m in masks]; ri = int(np.argmax(areas)); A = areas[ri]
    m = masks[ri]; ys, xs = np.where(m)
    (cx, cy), (bw, bh), ang = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
    if bw < bh: bw, bh, ang = bh, bw, ang + 90
    if ang > 45: ang -= 180
    if abs(ang) < 1.5 or lab.get("noangle"): ang = 0.0
    R = cv2.getRotationMatrix2D((cx, cy), ang, 1.0); md = cv2.warpAffine(m * 255, R, (x1 - x0, y1 - y0)) > 100
    rows = md.sum(1); thr_r = max(2, rows.max() * 0.12); bands = []; yy = 0
    while yy < len(rows):
        if rows[yy] > thr_r:
            s0 = yy
            while yy < len(rows) and rows[yy] > thr_r: yy += 1
            if yy - s0 > 4: bands.append((s0, yy - 1))
        yy += 1
    nl = len(lab["lines"])
    if len(bands) != nl:   # merge to the expected number of lines: take the nl tallest, in order
        bands = sorted(sorted(bands, key=lambda b: b[1] - b[0], reverse=True)[:nl]) if len(bands) > nl else bands
        if len(bands) < nl:
            t0, t1 = min(b[0] for b in bands), max(b[1] for b in bands); st = (t1 - t0) / nl
            bands = [(t0 + k * st, t0 + (k + 1) * st - 3) for k in range(nl)]
    ccy = (min(b[0] for b in bands) + max(b[1] for b in bands)) / 2
    layout = [((b[0] + b[1]) / 2 - ccy, (b[1] - b[0]) * 0.86) for b in bands]   # cap height ~ 86% of the ink band (outline/shadow)
    blk = render_block(lab["lines"], layout, lab.get("maxw", W - 60))
    blk = blk.rotate(-ang, resample=Image.BICUBIC, expand=True)
    blk_np = np.array(blk)
    # geometry per frame
    d = f"{outdir}/{lab['name']}"; os.makedirs(d, exist_ok=True)
    for fn in os.listdir(d): os.remove(os.path.join(d, fn))
    ref_w = bw; out_i = 0; first = None
    for i, mk in enumerate(masks):
        if areas[i] < 0.05 * A: continue
        if first is None: first = i
        ys, xs = np.where(mk); (qx, qy), (qw, qh), qa = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
        qw = max(qw, qh); sc = min(1.3, max(0.3, qw / ref_w)) if lab.get("scale", True) else 1.0
        alpha = min(1.0, areas[i] / (0.6 * A * sc * sc))
        im = cv2.resize(blk_np, (max(1, int(blk_np.shape[1] * sc)), max(1, int(blk_np.shape[0] * sc))), interpolation=cv2.INTER_AREA)
        im = im.copy(); im[:, :, 3] = (im[:, :, 3] * alpha).astype(np.uint8)
        canvas = np.zeros((H, W, 4), np.uint8)
        px, py = int(x0 + qx - im.shape[1] / 2), int(y0 + qy - im.shape[0] / 2)
        ax0, ay0 = max(0, px), max(0, py); ax1, ay1 = min(W, px + im.shape[1]), min(H, py + im.shape[0])
        canvas[ay0:ay1, ax0:ax1] = im[ay0 - py:ay1 - py, ax0 - px:ax1 - px]
        cv2.imwrite(f"{d}/{i - first:04d}.png", cv2.cvtColor(canvas, cv2.COLOR_RGBA2BGRA)); out_i = i - first + 1
    # fill holes (frames with tiny masks inside the run) by repeating the previous png
    for k in range(out_i):
        pth = f"{d}/{k:04d}.png"
        if not os.path.exists(pth): os.link(f"{d}/{k - 1:04d}.png", pth)
    fps = spec["fps"]
    sp["items"] = [it for it in sp["items"] if not it["pattern"].startswith(f"ov/{key}/{lab['name']}/")]
    sp["items"].append(dict(kind="seq", pattern=f"ov/{key}/{lab['name']}/%04d.png", n=out_i, t0=round((f0 + first) / fps + 1e-4, 4), t1=round((f0 + first + out_i) / fps, 4)))
    print(lab["name"], "frames", out_i, "angle", round(ang, 1), "bands", len(bands), "ref area", A, flush=True)
json.dump(sp, open(sp_path, "w"), indent=1)
