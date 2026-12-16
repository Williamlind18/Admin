#!/usr/bin/env python3
"""Our own map shot for video70: replaces the original's US map (frames 5433-5508, "a company out of Florida") with
Sweden in the same style: a satellite view (NASA Blue Marble Next Generation, public domain, via NASA GIBS) that
zooms from all of Sweden in on Uppsala, white county borders (Natural Earth 10m admin-1, public domain), Uppsala
county filled red, and the label "Uppsala / Sverige" like "Tallahassee / Florida".

Inputs in MAPDATA: bmng_merc.png + bmng_merc.json (Web Mercator mosaic, 700 m/px), water_mask.png (from the
BlueMarble_ShadedRelief_Bathymetry layer), bathy_merc.png, ne1/ne_10m_admin_1_states_provinces.shp.
Usage: video70_map.py MAPDATA OUT.mp4 [--nolabel] [--png 0,40,75]
"""
import argparse, json, math, subprocess
import cv2, numpy as np, shapefile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("mapdata"); ap.add_argument("out")
ap.add_argument("--nolabel", action="store_true", help="borders and red county only, no text or dot (text-free master)")
ap.add_argument("--png", default="")
ap.add_argument("--frames", type=int, default=76)
a = ap.parse_args()
D = a.mapdata
PNG = {int(x) for x in a.png.split(",") if x}
W, H, SS = 720, 1280, 2
OW, OH = W * SS, H * SS
NF = a.frames

meta = json.load(open(f"{D}/bmng_merc.json"))
X0, Y1, PX = meta["X0"], meta["Y1"], meta["PX"]
R = 6378137.0


def to_px(lon, lat):
    mx = R * math.radians(lon)
    my = R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return (mx - X0) / PX, (Y1 - my) / PX


# --- grade the satellite mosaic towards the original's look (vivid green land, deep navy sea) -------------------
src = cv2.imread(f"{D}/bmng_merc.png")[..., ::-1].astype(np.float32)
water = cv2.GaussianBlur(cv2.imread(f"{D}/water_mask.png", 0).astype(np.float32) / 255, (0, 0), 1.2)[..., None]
bathy = cv2.imread(f"{D}/bathy_merc.png")[..., ::-1].astype(np.float32)
LAND_MED, LAND_TGT = np.array([23, 34, 10], np.float32), np.array([20, 86, 38], np.float32)
land = LAND_TGT * np.power(np.maximum(src, 1) / LAND_MED, 0.85)
lum = src.mean(2, keepdims=True)
bright = np.clip((lum - 60) / 80, 0, 1)                    # snow and bare rock stay neutral, just brighter
land = land * (1 - bright) + np.clip(src * 1.25, 0, 255) * bright
NAVY = np.array([20, 23, 58], np.float32)
bl = bathy[..., 2:3]
var = np.clip((bl - np.median(bl)) / 60, -0.5, 0.8)          # shallows a little lighter, like the original's sea
rng = np.random.default_rng(7)
noise = cv2.GaussianBlur(rng.standard_normal(bl.shape[:2]).astype(np.float32), (0, 0), 18)
noise = (noise / (noise.std() + 1e-6))[..., None]              # soft swirls instead of a flat fill
sea = NAVY * (1 + 0.30 * var + 0.10 * noise)
img = np.clip(land * (1 - water) + sea * water, 0, 255).astype(np.uint8)
levels = [img]
while min(levels[-1].shape[:2]) > 600:
    levels.append(cv2.pyrDown(levels[-1]))

# --- Swedish counties ---------------------------------------------------------------------------------------------
r = shapefile.Reader(f"{D}/ne1/ne_10m_admin_1_states_provinces.shp")
fl = [f[0] for f in r.fields[1:]]
ia, iname = fl.index("adm0_a3"), fl.index("name")
counties = []   # (name, [Nx2 arrays in mosaic px])
for i, rec in enumerate(r.records()):
    if rec[ia] != "SWE":
        continue
    shp = r.shape(i)
    idx = list(shp.parts) + [len(shp.points)]
    parts = [np.array([to_px(x, y) for x, y in shp.points[idx[k]:idx[k + 1]]], np.float64) for k in range(len(idx) - 1)]
    counties.append((rec[iname], parts))
UPPSALA_CITY = to_px(17.6389, 59.8586)


# --- camera ---------------------------------------------------------------------------------------------------------
def ease(t):
    t = min(1.0, max(0.0, t))
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


C0, C1 = np.array(to_px(16.4, 62.4)), np.array(to_px(17.35, 59.55))
_, ytop = to_px(0, 69.4); _, ybot = to_px(0, 55.0)
HV0 = (ybot - ytop) * 1.02            # view height in mosaic px: all of Sweden
HV1 = 1.30e6 / PX                     # end: the Mälaren valley, Uppsala county about a quarter of the height
ZOOM_END = 34


def camera(f):
    if f <= ZOOM_END:
        t = ease(f / ZOOM_END)
        hv = math.exp(math.log(HV0) + (math.log(HV1) - math.log(HV0)) * t)
        c = C0 + (C1 - C0) * t
    else:
        hv = HV1 * (1 - 0.035 * (f - ZOOM_END) / (NF - 1 - ZOOM_END))   # slow drift-in, like the original's hold
        c = C1
    return c, hv


def ramp(f, f0, n):
    return min(1.0, max(0.0, (f - f0) / n))


FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_I = "/usr/share/fonts/opentype/inter/Inter-SemiBoldItalic.otf"


def label_layer(xy, alpha):
    """'Uppsala' (bold) over 'Sverige' (italic), white with a soft dark shadow, left of the city dot."""
    lay = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
    if alpha <= 0:
        return lay
    fb, fi = ImageFont.truetype(FONT_B, 42 * SS), ImageFont.truetype(FONT_I, 25 * SS)
    x, y = xy
    t1, t2 = "Uppsala", "Sverige"
    w1, w2 = fb.getlength(t1), fi.getlength(t2)
    right = x - 16 * SS
    top = y - 40 * SS
    txt = Image.new("L", (OW, OH), 0)
    d = ImageDraw.Draw(txt)
    d.text((right - w1, top), t1, font=fb, fill=255)
    d.text((right - w1 / 2 - w2 / 2, top + 50 * SS), t2, font=fi, fill=235)
    sh = txt.filter(ImageFilter.GaussianBlur(5 * SS)).point(lambda v: min(255, v * 2))
    lay.paste((0, 0, 0, int(170 * alpha)), (0, 0), sh)
    white = Image.new("RGBA", (OW, OH), (255, 255, 255, 0))
    white.putalpha(txt.point(lambda v: int(v * alpha)))
    lay.alpha_composite(white)
    # city dot
    dd = ImageDraw.Draw(lay)
    rr = 6 * SS
    dd.ellipse((x - rr - 3 * SS, y - rr - 3 * SS, x + rr + 3 * SS, y + rr + 3 * SS), fill=(20, 20, 20, int(150 * alpha)))
    dd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, int(255 * alpha)))
    return lay


enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
                        "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", a.out],
                       stdin=subprocess.PIPE)
for f in range(NF):
    c, hv = camera(f)
    s = OH / hv
    k = 0
    while s * 2 ** k < 0.5 and k + 1 < len(levels):
        k += 1
    sk = s * 2 ** k
    ck = c / 2 ** k
    M = np.array([[sk, 0, OW / 2 - ck[0] * sk], [0, sk, OH / 2 - ck[1] * sk]], np.float32)
    frame = cv2.warpAffine(levels[k], M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if True:
        ab, ar = ramp(f, 29, 6), ramp(f, 31, 6)
        lines = np.zeros((OH, OW), np.uint8)
        fill = np.zeros((OH, OW), np.uint8)
        for name, parts in counties:
            for p in parts:
                q = np.round(((p - c) * s + [OW / 2, OH / 2]) * 16).astype(np.int32)
                if name == "Uppsala":
                    cv2.fillPoly(fill, [q], 255, cv2.LINE_AA, shift=4)
                cv2.polylines(lines, [q], True, 255, 3, cv2.LINE_AA, shift=4)
        fr = frame.astype(np.float32)
        RED = np.array([250, 40, 38], np.float32)
        fa = (fill.astype(np.float32) / 255 * 0.9 * ar)[..., None]
        fr = fr * (1 - fa) + RED * fa
        la = (lines.astype(np.float32) / 255 * 0.92 * ab)[..., None]
        fr = fr * (1 - la) + 255 * la
        frame = fr.astype(np.uint8)
        al = 0.0 if a.nolabel else ramp(f, 38, 7)
        if al > 0:
            u = (np.array(UPPSALA_CITY) - c) * s + [OW / 2, OH / 2]
            im = Image.fromarray(frame).convert("RGBA")
            im.alpha_composite(label_layer(tuple(u), al))
            frame = np.array(im.convert("RGB"))
    out = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
    if f in PNG:
        Image.fromarray(out).save(f"map70_{f}.png")
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait()
print("done", NF)
