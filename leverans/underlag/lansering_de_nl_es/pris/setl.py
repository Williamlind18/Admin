#!/usr/bin/env python3
"""setl.py LANG KEY < json {index0: text} -> replace lines (0-based) in scripts/LANG/KEY.txt"""
import json, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g, k = sys.argv[1], sys.argv[2]; p = f"{W}/scripts/{g}/{k}.txt"
L = open(p, encoding="utf-8").read().rstrip("\n").split("\n")
for i, t in json.load(sys.stdin).items(): L[int(i)] = t
open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
