#!/usr/bin/env python3
"""Compare current scripts with the prompts used for the round-6 takes (u5_*.json); write update entries for changed paragraphs.
usage: retakes6.py OUT.json"""
import json, sys, os, glob
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(f"{W}/paras.json")); used = {}
for f in sorted(glob.glob(f"{W}/u5_*.json")) + sorted(glob.glob(f"{W}/u6_*.json")):
    for u in json.load(open(f)): used[u["label"]] = u
out = []
for lab, u in used.items():
    g, k, G = lab.split(); gi = int(G[1:])
    L = [l.strip() for l in open(f"{W}/scripts/{g}/{k}.txt", encoding="utf-8") if l.strip()]
    pr = " ".join(L[i] for i in P[k][gi - 1])
    if pr != u["prompt"]:
        out.append({"node_id": u["node_id"], "label": lab, "prompt": pr, "model_parameters": u["model_parameters"]})
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False)
print(len(out), "changed:", " ".join(o["label"].replace(" ", "_") for o in out))
