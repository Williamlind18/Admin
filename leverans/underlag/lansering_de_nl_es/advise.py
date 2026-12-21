#!/usr/bin/env python3
"""Per-sentence fit after voice.py: Swedish length vs natural length, delta to fix, planned deviation. usage: advise.py LANG KEY"""
import json, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g, k = sys.argv[1], sys.argv[2]
F = json.load(open(f"{W}/work/{g}/{k}/sent/fused.json"))["sentences"]; Pl = json.load(open(f"{W}/work/{g}/{k}/sent/plan.json"))["items"]
R = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{k}.txt")]
P = json.load(open(f"{W}/paras.json"))[k]
gof = {i: gi for gi, ids in enumerate(P, 1) for i in ids}
for gi, ids in enumerate(P, 1):
    sv = sum(float(R[i][2]) - float(R[i][1]) for i in ids); nat = sum(F[i]["dur_eff"] for i in ids)
    bad = any(abs(Pl[i]["start"] - float(R[i][1])) > 0.45 for i in ids)
    print(f"{g} {k} G{gi} ratio {nat/sv:.2f}{'  <-- FIX' if bad else ''}")
    if bad:
        for i in ids:
            s = float(R[i][2]) - float(R[i][1]); d = F[i]["dur_eff"]
            print(f"   s{i:02d} sv {s:4.1f} nat {d:4.1f} need {s-d:+.1f} dev {Pl[i]['start']-float(R[i][1]):+.2f} | {F[i]['text']}")
