#!/usr/bin/env python3
"""compact.py LANG KEY [G,G..] -> per paragraph ratio and per sentence: idx sv nat need | text (from the current take)"""
import json, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g, k = sys.argv[1], sys.argv[2]; sel = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
F = json.load(open(f"{W}/work/{g}/{k}/sent/fused.json"))["sentences"]
R = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{k}.txt")]
P = json.load(open(f"{W}/paras.json"))[k]
for gi, ids in enumerate(P, 1):
    if sel and gi not in sel: continue
    sv = sum(float(R[i][2]) - float(R[i][1]) for i in ids); nat = sum(F[i]["dur_eff"] for i in ids)
    print(f"G{gi} {nat/sv:.2f} need {sv-nat:+.1f}s")
    for i in ids:
        s = float(R[i][2]) - float(R[i][1]); d = F[i]["dur_eff"]
        print(f" {i:02d} {s:4.1f} {d:4.1f} {s-d:+.1f} | {F[i]['text']}")
