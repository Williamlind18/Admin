#!/usr/bin/env python3
"""Re-estimate paragraph ratios after a rewrite: measured natural length x (new syllables / taken syllables).
usage: reest.py LANG KEY   (needs work/LANG/KEY/sent/fused.json from voice.py)"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from syl import syllables
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g, k = sys.argv[1], sys.argv[2]
F = json.load(open(f"{W}/work/{g}/{k}/sent/fused.json"))["sentences"]
R = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{k}.txt")]
P = json.load(open(f"{W}/paras.json"))[k]
L = [l.strip() for l in open(f"{W}/scripts/{g}/{k}.txt", encoding="utf-8") if l.strip()]
out = []
for gi, ids in enumerate(P, 1):
    sv = sum(float(R[i][2]) - float(R[i][1]) for i in ids)
    nat = sum(F[i]["dur_eff"] * syllables(L[i], g) / max(1, syllables(F[i]["text"], g)) for i in ids)
    ch = any(L[i] != F[i]["text"] for i in ids)
    out.append(f"G{gi} {nat/sv:.2f}{'*' if ch else ''}")
print(g, k, " ".join(out), "(* = rewritten, needs a new take)")
