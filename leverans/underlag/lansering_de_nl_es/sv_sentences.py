#!/usr/bin/env python3
"""Swedish sentence table per ad: sentences from the Danish manus (Swedish line in parentheses), times from the Swedish .srt.
Writes ref/KEY.txt: idx<TAB>start<TAB>end<TAB>text  (1:1 with the sentences the translation must follow)."""
import re, sys, json, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = "/home/user/Admin/leverans/danmark/manus/"
KEYS = {"A1C2": "manus_b3-C3_da.txt", "A1C3": "manus_b3.1-C8_da.txt"}
for k in ["A2C2","A2C3","A2C4","A3C1","A3C2","A3C3","A3C5","A4C1","A4C2","A4C4","A5C2","A5C3","A5C5"]:
    KEYS[k] = f"manus_{k[:2]}-{k[2:]}_da.txt"

def srt(path):
    cues = []
    for b in open(path, encoding="utf-8-sig").read().strip().split("\n\n"):
        L = b.strip().split("\n")
        if len(L) < 3: continue
        a, c = L[1].split(" --> ")
        t = lambda s: int(s[:2])*3600 + int(s[3:5])*60 + float(s[6:].replace(",", "."))
        cues.append((t(a), t(c), " ".join(L[2:])))
    return cues

def words(s):
    return re.findall(r"[0-9a-zåäöéü]+", s.lower())

def manus(path):
    out, cur = [], None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\s*(\d+)\.\s+(.*)", line)
        if m:
            cur = {"n": int(m.group(1)), "da": m.group(2).strip(), "sv": ""}
            out.append(cur); continue
        m = re.match(r"\s*\((?:sv:\s*)?(.*)\)\s*$", line)
        if m and cur is not None and not cur["sv"]:
            cur["sv"] = m.group(1).strip()
    return out

rep = {}
for k, mf in KEYS.items():
    S = manus(MAN + mf)
    C = srt(f"{W}/sv/{k}.srt")
    # flatten cue words with cue index
    cw = []
    for i, (a, b, t) in enumerate(C):
        for w in words(t): cw.append((w, i))
    pos, rows, bad = 0, [], 0
    for s in S:
        ws = words(s["sv"])
        if not ws: bad += 1; continue
        # find first word near pos
        st = pos
        j = st
        # greedy match allowing small differences
        if pos < len(cw) and cw[pos][0] != ws[0]:
            for d in range(1, 6):
                if pos + d < len(cw) and cw[pos + d][0] == ws[0]: st = pos + d; break
        end = min(st + len(ws) - 1, len(cw) - 1)
        # adjust end to the last word of ws if found nearby
        for d in range(0, 4):
            for e in (end + d, end - d):
                if 0 <= e < len(cw) and cw[e][0] == ws[-1]: end = e; break
            else: continue
            break
        ci0, ci1 = cw[st][1], cw[end][1]
        if cw[st][0] != ws[0] or cw[end][0] != ws[-1]: bad += 1
        rows.append((C[ci0][0], C[ci1][1], s["sv"], s["da"]))
        pos = end + 1
    with open(f"{W}/ref/{k}.txt", "w") as f:
        for i, r in enumerate(rows, 1):
            f.write(f"{i}\t{r[0]:.3f}\t{r[1]:.3f}\t{r[2]}\n")
    rep[k] = (len(S), len(rows), bad, len(cw) - pos)
    print(k, "sentences", len(S), "rows", len(rows), "mismatch", bad, "unused cue words", len(cw) - pos)
