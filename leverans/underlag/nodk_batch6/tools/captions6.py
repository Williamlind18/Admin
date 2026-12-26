"""Captions for one NO/DA version: make_captions at the Swedish median height, then each event moved to the height of the
Swedish caption shown at that moment (work/capmap_KEY.json). --pill: Uproot-style white pills (black text).
usage: captions6.py LANG KEY [--pill] [--size 0.0854] [--ydef Y]"""
import json, re, subprocess, sys, statistics
from PIL import ImageFont
W0 = "/tmp/claude-0/s/088234394265/scratchpad/nodk6"
lang, k = sys.argv[1], sys.argv[2]; pill = "--pill" in sys.argv
def opt(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
cm = json.load(open(f"{W0}/work/capmap_{k}.json")); ys = [c[1] for c in cm if c[1] is not None]
ymed = opt("--ydef", round(statistics.median(ys), 3))
WD = f"{W0}/work/{lang}/{k}"
args = ["/usr/bin/python3", f"{W0}/tools/make_captions.py", f"{WD}/words_global.json", "--video", f"{W0}/sv/{k}.mp4", "--out-dir", WD,
        "--y", str(ymed), "--lang", lang, "--size", str(opt("--size", 0.0854))]
r = subprocess.run(args, capture_output=True, text=True)
if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
p = f"{WD}/captions.ass"; L = open(p, encoding="utf-8").read().split("\n")
H = int(re.search(r"PlayResY: (\d+)", "\n".join(L)).group(1)); Wd = int(re.search(r"PlayResX: (\d+)", "\n".join(L)).group(1))
def t2s(t): h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
def ycue(a, b):
    v = [c[1] for c in cm if c[1] is not None and a + 0.04 <= c[0] <= b - 0.04]
    if not v:
        mid = (a + b) / 2; near = sorted((abs(c[0] - mid), c[1]) for c in cm if c[1] is not None)
        v = [y for d, y in near[:3] if d < 0.6]
    if not v: return None
    bins = {}
    for y in v: bins.setdefault(round(y / 0.02), []).append(y)
    return statistics.median(max(bins.values(), key=len))
WG = json.load(open(f"{WD}/words_global.json"))
WG = WG if isinstance(WG, list) else WG.get("words", WG)
sents = {}
for w in WG:
    sn = w.get("sent", 0); a0, b0 = w["start"], w["end"]
    sents[sn] = (min(a0, sents[sn][0]), max(b0, sents[sn][1])) if sn in sents else (a0, b0)
def ysent(a, b):
    v = [c[1] for c in cm if c[1] is not None and a <= c[0] <= b]
    if not v: return None
    bins = {}
    for y in v: bins.setdefault(round(y / 0.025), []).append(y)
    best = max(bins.values(), key=len)
    return statistics.median(best) if len(best) >= max(3, 0.3 * len(v)) else None
SY = {sn: ysent(a0, b0) for sn, (a0, b0) in sents.items()}
ZONES = []
if "--zones" in sys.argv:
    for z in sys.argv[sys.argv.index("--zones") + 1].split(","):
        tt, yy = z.split(":"); z0, z1 = map(float, tt.split("-")); ZONES.append((z0, z1, None if yy == "hide" else float(yy)))
def sent_at(t):
    for sn, (a0, b0) in sents.items():
        if a0 - 0.05 <= t <= b0 + 0.05: return sn
    return None
moved = 0; ev = []
for i, l in enumerate(L):
    if not l.startswith("Dialogue:"): continue
    parts = l.split(","); a, b = t2s(parts[1]), t2s(parts[2])
    sn = sent_at((a + b) / 2); y = SY.get(sn) if sn is not None else ycue(a, b)
    if y is None or abs(y - ymed) < 0.03: y = ymed
    hide = False
    for z0, z1, zy in ZONES:
        if z0 <= (a + b) / 2 < z1:
            if zy is None: hide = True
            else: y = zy
    if hide: L[i] = ""; continue
    if y != ymed: moved += 1
    L[i] = re.sub(r"\\pos\((\d+),(\d+)\)", lambda m: f"\\pos({m.group(1)},{round(H * y)})", l)
    ev.append((a, b, y, re.sub(r"\{[^}]*\}", "", l.split(",", 9)[9]).replace("\\N", " ").strip()))
if not pill:
    open(p, "w", encoding="utf-8").write("\n".join(L)); print(lang, k, "captions", len(ev), "ymed", ymed, "moved", moved); sys.exit()
# pills (sizes for a 720-wide frame, scaled)
sc = Wd / 720; SIZE = round(31 * sc); pf = ImageFont.truetype("/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf", round(SIZE * 0.8205))
def ts(v): return f"{int(v // 3600)}:{int(v % 3600 // 60):02d}:{v % 60:05.2f}"
hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {Wd}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
       "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
       "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       f"Style: Pill,Montserrat ExtraBold,{SIZE},&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,1,0,0,5,10,10,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
out = []
for a, b, y, txt in ev:
    yp = round(y * H); w = pf.getlength(txt); pw, ph, r = int(w + 30 * sc), int(SIZE * 1.42), int(11 * sc)
    x0, y0 = Wd // 2 - pw // 2, yp - ph // 2
    path = (f"m {r} 0 l {pw - r} 0 b {pw} 0 {pw} 0 {pw} {r} l {pw} {ph - r} b {pw} {ph} {pw} {ph} {pw - r} {ph} "
            f"l {r} {ph} b 0 {ph} 0 {ph} 0 {ph - r} l 0 {r} b 0 0 0 0 {r} 0")
    out.append(f"Dialogue: 0,{ts(a)},{ts(b)},Pill,,0,0,0,,{{\\an7\\pos({x0},{y0})\\p1\\1c&HFFFFFF&\\bord0\\shad0}}{path}")
    out.append(f"Dialogue: 1,{ts(a)},{ts(b)},Pill,,0,0,0,,{{\\an5\\pos({Wd // 2},{yp + 1})}}{txt}")
open(p, "w", encoding="utf-8").write("\n".join(hdr + out) + "\n"); print(lang, k, "pills", len(ev), "ymed", ymed, "moved", moved)
