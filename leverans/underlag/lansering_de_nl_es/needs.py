#!/usr/bin/env python3
"""needs.py LANG KEY [thr] -> for paragraphs with a planned deviation > 0.45 s: sentences whose length differs from the Swedish slot by >= thr s (default 0.45)
format: sNN need(+longer/-shorter) dev | text"""
import json, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g, k = sys.argv[1], sys.argv[2]; thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
F = json.load(open(f"{W}/work/{g}/{k}/sent/fused.json"))["sentences"]; Pl = json.load(open(f"{W}/work/{g}/{k}/sent/plan.json"))["items"]
R = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{k}.txt")]
P = json.load(open(f"{W}/paras.json"))[k]
for gi, ids in enumerate(P, 1):
    if not any(abs(Pl[i]["start"] - float(R[i][1])) > 0.45 for i in ids): continue
    sv = sum(float(R[i][2]) - float(R[i][1]) for i in ids); nat = sum(F[i]["dur_eff"] for i in ids)
    print(f"{g} {k} G{gi} {nat/sv:.2f}")
    for i in ids:
        need = float(R[i][2]) - float(R[i][1]) - F[i]["dur_eff"]; dev = Pl[i]["start"] - float(R[i][1])
        if abs(need) >= thr or abs(dev) > 0.45: print(f"  s{i:02d} {need:+.1f} {dev:+.2f} | {F[i]['text']}")
