#!/usr/bin/env python3
"""Predict each translated paragraph's length vs the Swedish (syllables / voice rate). usage: predict.py KEY [LANG ...] [--v]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from syl import syllables
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATES = {"women": {"de": 4.91, "nl": 4.69, "es": 5.72}, "men": {"de": 4.45, "nl": 4.72, "es": 6.06}}
k = sys.argv[1]
VT = json.load(open(f"{W}/voices.json"))["ad"][k]; RATE = RATES.get(VT, RATES["women"]); langs = [a for a in sys.argv[2:] if not a.startswith("-")] or ["de", "nl", "es"]
P = json.load(open(f"{W}/paras.json"))[k]
R = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{k}.txt")]
S = [float(r[1]) for r in R]; E = [float(r[2]) for r in R]
for g in langs:
    L = [l.strip() for l in open(f"{W}/scripts/{g}/{k}.txt", encoding="utf-8") if l.strip()]
    if len(L) != len(R): print(g, k, "LINE COUNT", len(L), "vs", len(R)); continue
    out = []
    for gi, ids in enumerate(P, 1):
        sv = sum(E[i] - S[i] for i in ids); pr = sum(syllables(L[i], g) / RATE[g] for i in ids)
        out.append(f"G{gi} {pr/sv:.2f}")
        if "--v" in sys.argv:
            for i in ids:
                r = syllables(L[i], g) / RATE[g] / (E[i] - S[i])
                if r > 1.2 or r < 0.75: print(f"   {g} s{i:02d} {r:.2f} {E[i]-S[i]:.1f}s | {L[i][:80]}")
    tot = sum(syllables(x, g) for x in L) / RATE[g] / sum(E[i] - S[i] for i in range(len(R)))
    print(f"{g} {k} total {tot:.2f} | " + " ".join(out))
