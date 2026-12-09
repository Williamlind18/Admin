"""Append fixed texts (white Montserrat ExtraBold, black outline) to an ASS file.
usage: add_ass_text.py CAPTIONS.ass SPEC.txt   SPEC lines: t0|t1|x|y|size|outline|text  (x,y = centre in px)"""
import sys
ass, spec = sys.argv[1], sys.argv[2]
L = open(ass, encoding="utf-8").read().split("\n")
L = [l for l in L if not l.startswith("Style: Fixed") and "{\\fixed}" not in l]
i = next(n for n, l in enumerate(L) if l.startswith("Style: "))
L.insert(i + 1, "Style: Fixed,Montserrat ExtraBold,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,5,0,0,0,1")
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
for line in open(spec, encoding="utf-8"):
    if not line.strip() or line.startswith("#"): continue
    t0, t1, x, y, size, ol, text = line.rstrip("\n").split("|", 6)
    L.append(f"Dialogue: 1,{ts(float(t0))},{ts(float(t1))},Fixed,,0,0,0,,{{\\fixed}}{{\\an5\\pos({x},{y})\\fs{size}\\bord{ol}}}{text}")
open(ass, "w", encoding="utf-8").write("\n".join(L))
print("added fixed texts to", ass)
