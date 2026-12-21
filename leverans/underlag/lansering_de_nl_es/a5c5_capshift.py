"""Move captions to y 0.78 while the text message is on screen (345.0-348.1 s), as in the Swedish ad. usage: capshift.py LANG"""
import re, sys
p = f"/tmp/claude-0/s/088234394265/scratchpad/launch/work/{sys.argv[1]}/A5C5/captions.ass"
out = []
def sec(t): h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
n = 0
for l in open(p, encoding="utf-8"):
    if l.startswith("Dialogue:"):
        f = l.split(",", 9); t0 = sec(f[1])
        if 344.9 <= t0 < 348.1:
            l = re.sub(r"\\pos\((\d+),(\d+)\)", lambda m: f"\\pos({m.group(1)},{round(0.78 * 1280)})", l); n += 1
    out.append(l)
open(p, "w", encoding="utf-8").writelines(out); print("moved", n)
