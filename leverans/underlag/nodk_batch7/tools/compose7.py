"""NO/DK batch 7: build one b10 ad in Norwegian or Danish on the Swedish nb10 ad's timeline.
  frames 0..nV-1   the Swedish nb10 opening with its Swedish captions removed (clean/open/KEY.mp4) + the NO/DA headline
                   (box at least as large as the Swedish box, same style and place: batch 10's headline_layer)
  frames nV..      the NO/DA parent, captions removed (clean/LANG_C_body.mp4, first frame F0), from parent frame round(Tv*fps)
  + captions (cap/LANG_KEY/final.ass) + the mix (mix/LANG_KEY.wav), straight into the final mp4 (<= ~93 MB).
usage: compose7.py LANG KEY [--png T1,T2,...]   (--png writes check frames to chk/ instead of rendering)"""
import sys, os, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"
sys.path.insert(0, W7)
from cfg10 import PAR, ADS, timing
os.chdir(W7)
FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
FONTS = "/tmp/claude-0/s/088234394265/scratchpad/fonts"
F0 = {"C1": 198, "C2": 270, "C3": 180, "C4": 45, "C5": 117}
PATCH = {("no", "C1"): ("clean/no_C1_patch.mp4", 4486)}       # NO C1: the caption the parent moved up to y 0.22 (149.6-151.0 s)

ap = argparse.ArgumentParser(); ap.add_argument("lang"); ap.add_argument("key"); ap.add_argument("--png"); ap.add_argument("--out")
x = ap.parse_args()
L, K = x.lang, x.key; C = K[:2]; h = int(K[3]) - 1
a = ADS[K]; p = PAR[a["par"]]; W, H, fps = p["W"], p["H"], p["fps"]
FR = "30000/1001" if abs(fps - 29.97) < 0.01 else "30"
hooks = json.load(open("scripts/hooks.json"))
NEW, SVH = hooks[C][f"head_{L}"][h], a["head"]
nV = int(round(timing(K)["Vo"] * PAR[ADS[K]["par"]]["fps"]))   # as b10_build (open_jobs.txt holds nV + 4 cleaned frames)
Tvf = int(round(p["Tv"] * fps))


def nframes(f):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                               "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip())


def headline(txt, minbox=None):
    """batch 10's headline_layer; with minbox=(bw, bh) the box is never smaller than that (it must cover the Swedish box)"""
    Z = 2; size = 0.040 * H * Z
    f = ImageFont.truetype(FONT, int(size))
    maxw = 0.86 * W * Z
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    words = txt.split(); lines = [txt]
    if d0.textlength(txt, font=f) > maxw - size:
        best = None
        for k in range(1, len(words)):
            l1, l2 = " ".join(words[:k]), " ".join(words[k:])
            m = max(d0.textlength(l1, font=f), d0.textlength(l2, font=f))
            if best is None or m < best[0]: best = (m, [l1, l2])
        lines = best[1]
        while max(d0.textlength(l, font=f) for l in lines) > maxw - size:
            size *= 0.95; f = ImageFont.truetype(FONT, int(size))
    hb = f.getbbox("HÅ"); capH = hb[3] - f.getbbox("H")[1]
    lh = size * 1.18; padx, pady = size * 0.55, size * 0.42
    tw = max(d0.textlength(l, font=f) for l in lines)
    bw = tw + 2 * padx; bh = capH + (len(lines) - 1) * lh + 2 * pady
    ty = 0.0
    if minbox:
        if minbox[0] > bw: bw = minbox[0]
        if minbox[1] > bh: ty = (minbox[1] - bh) / 2; bh = minbox[1]
    lay = Image.new("RGBA", (W * Z, H * Z), (0, 0, 0, 0))
    cy = 0.175 * H * Z; x0 = (W * Z - bw) / 2; y0 = cy - bh / 2
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + size * 0.08, x0 + bw, y0 + bh + size * 0.08], radius=size * 0.32, fill=(0, 0, 0, 70))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.18)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=size * 0.32, fill=(255, 255, 255, 255))
    top = f.getbbox("H")[1]
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f)
        d.text(((W * Z - lw) / 2, y0 + ty + pady + i * lh - top), l, font=f, fill=(0, 0, 0, 255))
    return np.asarray(lay.resize((W, H), Image.LANCZOS)).astype(np.float32), (bw, bh)


def comp(frame, layer):
    al = layer[:, :, 3:4] / 255.0
    return (layer[:, :, :3] * al + frame.astype(np.float32) * (1 - al)).round().clip(0, 255).astype(np.uint8)


def reader(f, skip=0):
    pr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],   # every decoded frame, in order: joined chunks can carry mixed time bases
                          stdout=subprocess.PIPE)
    n = W * H * 3
    for _ in range(skip): pr.stdout.read(n)
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


_, svbox = headline(SVH)
head, nbox = headline(NEW, svbox)
N = nframes(f"sv/{K}.mp4")
body_f = f"clean/{L}_{C}_body.mp4"
nb = nframes(body_f)
assert nV + (F0[C] + nb - Tvf) >= N - 2, (nV, F0[C], nb, Tvf, N)
print(K, L, f"{W}x{H}@{FR} nV={nV} N={N} head '{NEW}' box {nbox[0]/2:.0f}x{nbox[1]/2:.0f} (sv {svbox[0]/2:.0f}x{svbox[1]/2:.0f})", flush=True)
patch = PATCH.get((L, C)); pfr = None
if patch: pfr = list(reader(patch[0]))

want = set(int(round(float(t) * fps)) for t in x.png.split(",")) if x.png else None
enc = None
if not want:
    out = x.out or f"out/{L}/{K}.mp4"; os.makedirs(os.path.dirname(out), exist_ok=True)
    dur = N / fps
    vmax = int(93 * 8 * 1024 / dur - 170)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FR, "-i", "-",
                            "-i", f"mix/{L}_{K}.wav", "-filter_complex", f"[0:v]ass='cap/{L}_{K}/final.ass':fontsdir='{FONTS}'[v]",
                            "-map", "[v]", "-map", "1:a", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "20", "-maxrate", f"{vmax}k",
                            "-bufsize", f"{vmax * 2}k", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                            "-movflags", "+faststart", out], stdin=subprocess.PIPE)


def emit(i, fr):
    if enc: enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    elif i in want: Image.fromarray(fr).save(f"chk/{L}_{K}_f{i / fps:07.2f}.png")


i = 0
OPEN = f"clean/open/{K}.mp4" if (os.path.exists(f"clean/open/{K}.mp4") or enc) else f"sv/{K}.mp4"   # test frames before the opening is cleaned
for fr in reader(OPEN):
    if i >= nV: break
    emit(i, comp(fr, head)); i += 1
assert i == nV, (i, nV)
last = None
for k, fr in enumerate(reader(body_f, Tvf - F0[C])):
    if i >= N: break
    pf = Tvf + k
    if pfr and patch[1] <= pf < patch[1] + len(pfr): fr = pfr[pf - patch[1]]
    emit(i, fr); i += 1; last = fr
    if want is not None and i > max(want): break
while enc and i < N:          # a frame or two short: hold the last one
    emit(i, last); i += 1
if enc:
    enc.stdin.close(); enc.wait()
    print("->", out, round(os.path.getsize(out) / 2 ** 20, 1), "MB", round(N / fps, 2), "s")
