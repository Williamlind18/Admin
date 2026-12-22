"""Frames inside Swedish speech that got no caption mask but have masked neighbours within 4 frames: use the union of the
nearest masks before and after. usage: gapmasks.py KEY -> clean/KEY_gaps.json"""
import json, sys
k = sys.argv[1]
M = {int(f): r for f, r in json.load(open(f"clean/{k}_masks_f.json")).items()}
R = [l.rstrip("\n").split("\t") for l in open(f"ref/{k}.txt") if l.strip()]
out = {}
for r in R:
    a, b = int(float(r[1]) * 30), int(float(r[2]) * 30) + 2
    for f in range(a, b):
        if f in M: continue
        p = next((M[g] for g in range(f - 1, f - 5, -1) if g in M), None)
        n = next((M[g] for g in range(f + 1, f + 5) if g in M), None)
        rs = (p or []) + (n or [])
        if rs: out[str(f)] = rs
json.dump(out, open(f"clean/{k}_gaps.json", "w")); print(k, len(out), "gap frames")
