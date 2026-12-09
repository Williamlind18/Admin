"""Restyle Cap events of a captions.ass into the 'white bar' look (ad 08 / Maskinrent 10 video37):
a white rounded box behind black Montserrat ExtraBold text. Each Cap event becomes a box event (layer 0)
and a text event (layer 1). Measured on the Swedish original: box h 70, centre y 637 (900 high), text
263 px wide for 'Sen skyllde jag' = ASS fs 52 (= PIL size 33).
usage: ass_whitebar.py IN.ass OUT.ass [--y 637] [--fs 52] [--pil 33] [--h 70] [--pad 90] [--minw 400] [--r 10]"""
import re, sys
from PIL import ImageFont
FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"
src, dst = sys.argv[1], sys.argv[2]
def opt(k, d):
    return type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
Y = opt("--y", 637); FS = opt("--fs", 52); PIL = opt("--pil", 33); BH = opt("--h", 70); PAD = opt("--pad", 90)
MINW = opt("--minw", 400); R = opt("--r", 10)
fnt = ImageFont.truetype(FONT, PIL)
L = open(src, encoding="utf-8").read().split("\n")
res = [int(l.split(":")[1]) for l in L if l.startswith("PlayResX:")]; PW = res[0] if res else 720
out = []
for l in L:
    if l.startswith("Style: Cap,"):
        out.append(l)
        out.append("Style: Bar,Montserrat ExtraBold,20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1")
        out.append(f"Style: BarText,Montserrat ExtraBold,{FS},&H00000000,&H00000000,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1")
        continue
    m = re.match(r"Dialogue: (\d+),([^,]*),([^,]*),Cap,([^,]*),(\d+),(\d+),(\d+),([^,]*),(.*)$", l)
    if not m:
        out.append(l); continue
    st, en, txt = m.group(2), m.group(3), m.group(9)
    plain = re.sub(r"\{[^}]*\}", "", txt).replace("\\N", " ").strip()
    fad = re.search(r"\\fad\(\d+,\d+\)", txt); fad = fad.group(0) if fad else ""
    tw = fnt.getlength(plain)
    w = min(max(tw + 2 * PAD, MINW), PW - 30); x0 = round(PW / 2 - w / 2); y0 = round(Y - BH / 2)
    w = round(w); r = R; k = 0.4477 * r  # bezier corner
    path = (f"m {r} 0 l {w - r} 0 b {w - k} 0 {w} {k} {w} {r} l {w} {BH - r} b {w} {BH - k} {w - k} {BH} {w - r} {BH} "
            f"l {r} {BH} b {k} {BH} 0 {BH - k} 0 {BH - r} l 0 {r} b 0 {k} {k} 0 {r} 0")
    out.append(f"Dialogue: 0,{st},{en},Bar,,0,0,0,,{{\\pos({x0},{y0}){fad}\\p1}}{path}{{\\p0}}")
    out.append(f"Dialogue: 1,{st},{en},BarText,,0,0,0,,{{\\pos({PW // 2},{Y}){fad}}}{plain}")
open(dst, "w", encoding="utf-8").write("\n".join(out))
print("whitebar", dst, sum(1 for l in out if ",Bar," in l), "events")
