"""video70: draw the Swedish versions of the original's graphic text on the text-free footage, in the original's
style (heavy sans, vertical gradient fill, dark drop shadow, coloured glow on the enzyme titles), with a word-by-word
pop-in where the original animates in, plus our closing still. Captions and audio are added later by render.py.

Usage: video70_render.py TEXTFRI.mp4 OUT.mp4 [--src src.mp4] [--start F --end F] [--png F,F]
"""
import argparse, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import sys
ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("out")
ap.add_argument("--src", default="src.mp4")
ap.add_argument("--start", type=int, default=0); ap.add_argument("--end", type=int, default=9976)
ap.add_argument("--png", default=""); ap.add_argument("--crf", default="14")
ap.add_argument("--endcard", default="endcard70.png")
ap.add_argument("--map", default="map70.mp4", help="our Sweden map shot with the Uppsala label (frames 5433-5508)")
a = ap.parse_args(sys.argv[1:] if __name__ == "__main__" else ["x", "y", "--endcard", ""])
W, H, NF = 720, 1280, 9976
PNG = {int(x) for x in a.png.split(",") if x}
BLACK_F = "fonts/Montserrat-Black.ttf"

GRAD = {  # (top, bottom) fill colours
    "white": ((255, 255, 255), (214, 206, 192)),
    "cyan": ((160, 248, 255), (18, 188, 228)),
    "yellow": ((255, 255, 160), (240, 214, 0)),
    "blue_t": ((215, 242, 255), (125, 205, 245)), "blue_s": ((150, 218, 250), (60, 160, 225)),
    "green_t": ((225, 255, 205), (140, 236, 112)), "green_s": ((160, 250, 130), (60, 200, 64)),
    "yel_t": ((255, 252, 205), (246, 232, 112)), "yel_s": ((255, 246, 135), (230, 200, 40)),
}
GLOW = {"blue": (70, 160, 255), "green": (80, 230, 90), "yel": (250, 220, 60)}


def font_for(text, cap, maxw):
    """Montserrat Black sized so its cap height is `cap`, shrunk to fit maxw."""
    size = int(cap / 0.70)
    while size > 10:
        f = ImageFont.truetype(BLACK_F, size)
        if f.getlength(text) <= maxw:
            return f
        size -= 1
    return ImageFont.truetype(BLACK_F, size)


def line_layer(text, cap, cy_top, grad, maxw=620, cx=360, glow=None):
    """RGBA full-frame layer with one centred line, plus per-word x-ranges for the reveal."""
    f = font_for(text, cap, maxw)
    bb = f.getbbox(text)
    tw = f.getlength(text)
    x = cx - tw / 2
    y = cy_top - (f.getbbox("H")[1])
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
    top, bot = grad
    yy = np.linspace(0, 1, H)[:, None]
    y0, y1 = cy_top, cy_top + cap
    t = np.clip((np.arange(H)[:, None] - y0) / max(1, (y1 - y0)), 0, 1)
    fill = np.zeros((H, W, 4), np.float32)
    for k in range(3):
        fill[..., k] = top[k] + (bot[k] - top[k]) * t
    fill[..., 3] = np.asarray(mask, np.float32)
    layer = Image.fromarray(fill.astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((10, 10, 20, 170), (3, 5), mask)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    if glow:
        g = Image.new("RGBA", (W, H), glow + (0,))
        g.putalpha(mask.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.85)))
        out.alpha_composite(g)
    out.alpha_composite(layer)
    words, pos, cur = text.split(" "), [], x
    for i, w in enumerate(words):
        wl = f.getlength(w)
        pos.append((cur, cur + wl))
        cur += wl + f.getlength(" ")
    return out, pos


def block(lines, f_in, ramp, f_out):
    """lines: [(text, cap, top_y, grad, glow)], visible f_in..f_out, words pop in over `ramp` frames."""
    built = [line_layer(t, c, y, GRAD[g], glow=GLOW.get(gl) if gl else None) for t, c, y, g, gl in lines]
    nwords = sum(len(p) for _, p in built)
    return {"f_in": f_in, "f_out": f_out, "ramp": ramp, "lines": built, "nwords": nwords}


BLOCKS = [
    block([("ALFA-AMYLAS", 42, 562, "blue_t", "blue"), ("BRYTER NER HINNAN", 33, 614, "blue_s", None)], 5770, 8, 5871),
    block([("PROTEAS", 42, 562, "green_t", "green"), ("BRYTER NER DJURHÅR", 33, 614, "green_s", None)], 5873, 8, 6013),
    block([("LIPAS", 42, 562, "yel_t", "yel"), ("TAR BORT FETTET", 33, 614, "yel_s", None)], 6014, 8, 6103),
    block([("ÖVER 15 000 KUNDER", 34, 817, "white", None), ("HAR GJORT BYTET", 40, 858, "cyan", None)], 8472, 12, 8542),
    block([("BETYG 4,8/5", 50, 842, "white", None)], 8544, 3, 8571),
    block([("KÖP 2 OCH FÅ", 45, 254, "white", None), ("40 % RABATT", 45, 312, "cyan", None)], 9085, 8, 9132),
    block([("FÖR CA", 43, 297, "white", None), ("300 KR/PAKET", 62, 355, "yellow", None)], 9165, 10, 9224),
    block([("30 DAGARS", 55, 575, "white", None), ("PENGARNA-TILLBAKA-GARANTI", 30, 645, "yellow", None)], 9257, 5, 9300),
    block([("FUNKAR DET INTE?", 48, 251, "white", None), ("SKICKA TILLBAKA.", 52, 304, "cyan", None)], 9302, 12, 9349),
]


def draw_block(img, b, f):
    k = f - b["f_in"]
    shown = b["nwords"] if k >= b["ramp"] else int(np.ceil((k + 1) / max(1, b["ramp"]) * b["nwords"]))
    frame = Image.fromarray(img).convert("RGBA")
    widx = 0
    for layer, pos in b["lines"]:
        arr = np.asarray(layer).copy()
        keep = np.zeros(W, bool)
        for j, (x0, x1) in enumerate(pos):
            if widx + j < shown:
                keep[max(0, int(x0) - 8):min(W, int(x1) + 12)] = True
        arr[:, ~keep, 3] = 0
        frame.alpha_composite(Image.fromarray(arr, "RGBA"))
        widx += len(pos)
    return np.asarray(frame.convert("RGB")).copy()


# message bubble: Swedish text in the emptied bubble while the bubble is on screen
BUB_F = ImageFont.truetype("fonts/Inter-Medium.ttf", 23)


def bubble_text(img, s):
    reg = s[790:915, 300:660]
    white = (reg.min(2) > 225).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8)
    if n < 2:
        return img
    k = 1 + int(np.argmax(st[1:, 4]))
    x, y, w, h = st[k][:4]
    if st[k][4] < 12000:          # bubble still popping in
        return img
    frame = Image.fromarray(img)
    d = ImageDraw.Draw(frame)
    X, Y = 300 + x + 22, 790 + y + 14
    d.text((X, Y), "Hon ville ha tillbaka den.", font=BUB_F, fill=(17, 17, 17))
    d.text((X, Y + 32), "Tack.", font=BUB_F, fill=(17, 17, 17))
    return np.asarray(frame).copy()


END = np.asarray(Image.open(a.endcard).convert("RGB")) if a.endcard else None
END0 = 9786

def reader(path, start):
    """Raw frames from frame `start` on. -ss T drops every frame before T, so seeking to (s + 0.25) / 30 starts at
    frame s + 1; from frame 0, read without -ss (seeking to 0.25 frames dropped frame 0 and shifted everything)."""
    if start == 0:
        return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    s = max(0, start - 3)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{(s + 0.25) / 30:.5f}", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    for _ in range(start - s - 1):
        p.stdout.read(W * H * 3)
    return p


if __name__ != "__main__":
    raise SystemExit
n = W * H * 3
MAP0, MAP = 5433, None
if a.map:
    _mb = subprocess.run(["ffmpeg", "-v", "error", "-i", a.map, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    MAP = np.frombuffer(_mb, np.uint8).reshape(-1, H, W, 3)
    assert len(MAP) == 76, len(MAP)
bp, sp = reader(a.base, a.start), reader(a.src, a.start)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", a.crf, "-preset", "medium", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
for f in range(a.start, min(a.end, NF)):
    bb, sb = bp.stdout.read(n), sp.stdout.read(n)
    if len(bb) < n:
        break
    img = np.frombuffer(bb, np.uint8).reshape(H, W, 3).copy()
    if MAP is not None and MAP0 <= f < MAP0 + len(MAP):
        img = MAP[f - MAP0].copy()
    s = np.frombuffer(sb, np.uint8).reshape(H, W, 3)
    for b in BLOCKS:
        if b["f_in"] <= f <= b["f_out"]:
            img = draw_block(img, b, f)
    if 9001 <= f <= 9050:
        img = bubble_text(img, s)
    if END is not None and f >= END0 - 6:
        al = min(1.0, (f - (END0 - 7)) / 7)
        img = (img * (1 - al) + END * al).astype(np.uint8)
    if f in PNG:
        Image.fromarray(img).save(f"chk70_{f}.png")
    enc.stdin.write(img.tobytes())
    if f % 1000 == 0:
        print("frame", f, flush=True)
for p in (bp, sp):
    p.stdout.close(); p.terminate(); p.wait()
enc.stdin.close(); enc.wait()
print("done")
