#!/usr/bin/env python3
"""setlines.py LANG KEY  (stdin: lines 'N<TAB>new text') -> replaces line N (0-based) of scripts/LANG/KEY.txt"""
import sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lang, key = sys.argv[1], sys.argv[2]; p = f"{W}/scripts/{lang}/{key}.txt"
L = [l.rstrip("\n") for l in open(p, encoding="utf-8") if l.strip()]
for line in sys.stdin:
    if not line.strip(): continue
    n, t = line.rstrip("\n").split("\t", 1); L[int(n)] = t.strip()
open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
