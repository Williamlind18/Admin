"""Captions for one NO/DK batch 7 ad: make_captions (1-3 words, Montserrat ExtraBold) at the parent's caption height and
size, then: very short chunks merged into a neighbour, events moved where the parent shows its captions elsewhere, and for
Cooper (CP) no captions while the chat bubbles / offer pills / price carry the words (as video65_fix_caps.py).
usage: caps7.py LANG KEY   -> cap/LANG_KEY/final.ass, cap/LANG_KEY/subtitles.srt"""
import sys, os, re, subprocess
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"
sys.path.insert(0, W7); os.chdir(W7)
from cfg10 import PAR, ADS, timing
SK = "/home/user/Admin/.claude/skills/ad-video-localizer/scripts"
L, K = sys.argv[1], sys.argv[2]
CAP = {"video52": 38, "video22": 59, "b6c4": 38, "video39": 56, "mr9": 39}
OD = f"cap/{L}_{K}"; os.makedirs(OD, exist_ok=True)
if K == "CP":
    y, size, H, shift, moves = 0.645, 0.0854, 1280, 0.0, []
else:
    a = ADS[K]; p = PAR[a["par"]]; y, H = p["cap_y"], p["H"]; size = CAP[a["par"]] / p["W"]; shift = timing(K)["shift"]
    moves = []                                            # (parent t0, parent t1, y)
    if a["par"] == "video39": moves.append((55.6, 58.6, 0.365))
    if a["par"] == "video52" and L == "no": moves.append((149.6, 151.0, 0.222))
r = subprocess.run(["/usr/bin/python3", f"{SK}/make_captions.py", f"work/{L}/{K}/words_global.json", "--video", f"sv/{K}.mp4", "--out-dir", OD,
                    "--y", str(y), "--size", f"{size:.4f}", "--lang", L], capture_output=True, text=True)
if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
lines = open(f"{OD}/captions.ass", encoding="utf-8").read().split("\n")
head = [l for l in lines if not l.startswith("Dialogue:")]
ev = []
for l in lines:
    if not l.startswith("Dialogue:"): continue
    pre, txt = l.split(",,", 1)[0], l
    parts = l.split(",", 9)
    ev.append(dict(s=parts[1], e=parts[2], text=parts[9]))


def t2s(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


def s2t(x):
    x = max(0.0, x); h = int(x // 3600); m = int(x % 3600 // 60); s = x - h * 3600 - m * 60
    return f"{h}:{m:02d}:{s:05.2f}"


def body(t):  # text without override tags
    return re.sub(r"\{[^}]*\}", "", t)


def tags(t):
    return re.match(r"^(\{[^}]*\})*", t).group(0)


for e in ev: e["s"], e["e"] = t2s(e["s"]), t2s(e["e"])
# merge chunks shorter than 0.30 s into a neighbour when the result stays 1-3 words and <= 18 characters
i, merged = 0, 0
while i < len(ev):
    e = ev[i]
    if e["e"] - e["s"] < 0.30:
        for j in (i + 1, i - 1):
            if 0 <= j < len(ev):
                o = ev[j]; gap = (o["s"] - e["e"]) if j > i else (e["s"] - o["e"])
                t = (body(e["text"]) + " " + body(o["text"])) if j > i else (body(o["text"]) + " " + body(e["text"]))
                if gap < 0.05 and len(t.split()) <= 3 and len(t) <= 20:
                    keep = re.sub(r"\\fs\d+", "", tags(ev[min(i, j)]["text"])).replace("{}", "")
                    o["text"] = keep + t; o["s"], o["e"] = min(o["s"], e["s"]), max(o["e"], e["e"])
                    ev.pop(i); merged += 1; i -= 1; break
    i += 1
# parent shows captions at another height
moved = 0
for e in ev:
    mid = (e["s"] + e["e"]) / 2 - shift
    for t0, t1, yy in moves:
        if t0 <= mid <= t1:
            e["text"] = re.sub(r"\\pos\((\d+),(\d+)\)", lambda m: f"\\pos({m.group(1)},{int(round(yy * H))})", e["text"]); moved += 1
dropped = 0
if K == "CP":   # chat bubbles 7825-7900, pills + price 8433-8550: no captions; the 30-day caption starts with the badge (8552)
    fr = lambda f: f * 125 / 2997
    CH, PP, BD = (fr(7825), fr(7901)), (fr(8433), fr(8552)), fr(8552)
    out = []
    for e in ev:
        if e["s"] < CH[1] and e["e"] > CH[0]: dropped += 1; continue
        if PP[0] <= e["s"] < PP[1]:
            if e["e"] > BD + 0.25: e["s"] = BD
            else: dropped += 1; continue
        elif e["s"] < PP[0] < e["e"]: e["e"] = PP[0]
        out.append(e)
    ev = out
with open(f"{OD}/final.ass", "w", encoding="utf-8") as f:
    f.write("\n".join(l for l in head if l.strip() or True).rstrip("\n") + "\n")
    for e in ev:
        f.write(f"Dialogue: 0,{s2t(e['s'])},{s2t(e['e'])},Cap,,0,0,0,,{e['text']}\n")
print(f"{L} {K}: {len(ev)} captions (merged {merged}, moved {moved}, dropped {dropped}) y={y} size={size:.4f}")
