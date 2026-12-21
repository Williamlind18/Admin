#!/usr/bin/env python3
"""relabels.py "LANG KEY Gnn" ... -> update list (prompt from the current script) for existing nodes; moves old takes aside."""
import json, sys, os, shutil
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(f"{W}/voices.json")); P = json.load(open(f"{W}/paras.json")); N = json.load(open(f"{W}/nodes.json"))
ups = []; os.makedirs(f"{W}/takes/old3", exist_ok=True)
for lab in sys.argv[1:]:
    g, k, G = lab.split(); gi = int(G[1:])
    L = [l.strip() for l in open(f"{W}/scripts/{g}/{k}.txt", encoding="utf-8") if l.strip()]
    ups.append({"node_id": N[lab], "prompt": " ".join(L[x] for x in P[k][gi - 1]),
                "model_parameters": {"voice_id": V[V["ad"][k]][g], "language_code": g, "output_format": "mp3_44100_128"}})
    for ext in ("mp3", "words.json", "meta.json"):
        f = f"{W}/takes/{g}_{k}_{G}.{ext}"
        if os.path.exists(f): shutil.move(f, f"{W}/takes/old3/{g}_{k}_{G}.{ext}")
print(json.dumps(ups, ensure_ascii=False))
print(" ".join(u["node_id"] for u in ups), file=sys.stderr)
